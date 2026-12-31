/* SPDX-License-Identifier: MIT */
#include <zephyr/kernel.h>
#include <zephyr/init.h>
#include <zephyr/drivers/i2c.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/drivers/adc.h>
#ifdef __ZEPHYR__
#if DT_NODE_HAS_PROP(DT_PATH(zephyr_user), t20_emulator_80_ma)
#define T20_CHARGE_MA 80
#endif
#endif
#include "bq.h"
#include "snapshot.h"

#define USER DT_PATH(zephyr_user)
/* The earlier shared board name uses an electrically opposite permit.
 * Refuse to compile this port with the earlier GPIO flags. Hardware ID
 * remains the assembler's responsibility because the pin is the same. */
BUILD_ASSERT(DT_GPIO_FLAGS(USER, charge_permit_gpios) == GPIO_ACTIVE_HIGH,
	     "Requires active-high PERMIT board and a compatible overlay");
#define EMULATOR DT_NODE_HAS_PROP(USER, t20_emulator_only)
static const struct device *const bus = DEVICE_DT_GET(DT_PHANDLE(USER, bq25186_i2c));
static const struct adc_dt_spec cell = ADC_DT_SPEC_GET(USER);
static const struct gpio_dt_spec gate = GPIO_DT_SPEC_GET(USER, charge_permit_gpios);
static const struct gpio_dt_spec alert = GPIO_DT_SPEC_GET(USER,bq_alert_gpios);
static struct gpio_callback alert_cb;
static bool alert_ok, pending, expired, gpio_error;
static int64_t lease = -1, sample_start;
static K_SEM_DEFINE(wake,0,1);
static bool gate_ok;
static bool adc_ok;
static struct t20_policy policy;
static struct bq_state bq;
static struct t20_snapshot latest;
static int64_t stamp = -1;
extern void t20_wake_radio(void);
static struct k_spinlock lock;

static int bq_read(uint8_t reg, uint8_t *v)
{
	return i2c_reg_read_byte(bus, BQ_ADDR, reg, v);
}
static int bq_write(uint8_t reg, uint8_t v)
{
	return i2c_reg_write_byte(bus, BQ_ADDR, reg, v);
}
static int64_t clock_ms(void) { return k_uptime_get(); }
static void interrupt(const struct device *dev, struct gpio_callback *cb, uint32_t pins)
{
	ARG_UNUSED(dev); ARG_UNUSED(cb); ARG_UNUSED(pins);
	/* Never race the owner reading RC status or clear a timer trip by
	 * toggling CE here. Reject new permits and wake the owner now. */
	k_spinlock_key_t key = k_spin_lock(&lock);
	pending = true;
	k_spin_unlock(&lock,key);
	k_sem_give(&wake);
}
static void expire(struct k_timer *timer)
{
	ARG_UNUSED(timer);
	k_spinlock_key_t key = k_spin_lock(&lock);
	if (lease >= 0 && clock_ms() >= lease) {
		/* If a cause may be destroyed by this forced CE edge, latch off. */
		if (gpio_pin_set_dt(&gate,false) || pending) gpio_error = true;
		lease = -1;
		expired = true;
	}
	k_spin_unlock(&lock,key);
	k_sem_give(&wake);
}
static K_TIMER_DEFINE(guard,expire,NULL);
static int bq_event(void)
{
	k_spinlock_key_t key = k_spin_lock(&lock);
	int active = alert_ok ? gpio_pin_get_dt(&alert) : -1;
	int result = (active<0 || gpio_error) ? -1 : (pending || expired || active);
	pending = expired = false;
	k_spin_unlock(&lock,key);
	return result;
}
static int bq_gate(bool permit)
{
	if (!gate_ok) return -EIO;
	k_spinlock_key_t key = k_spin_lock(&lock);
	int64_t left = sample_start + BQ_EXPIRE - clock_ms();
	bool blocked = permit && (!EMULATOR || pending || expired || gpio_error ||
				    !alert_ok || left <= 0);
	int e = gpio_pin_set_dt(&gate, permit && !blocked);
	lease = (!e && permit && !blocked) ? sample_start + BQ_EXPIRE : -1;
	k_spin_unlock(&lock,key);
	if (e) return -EIO;
	if (blocked) return 1;
	if (permit) k_timer_start(&guard,K_MSEC(left),K_NO_WAIT);
	k_busy_wait(25);
	/* Sense only the P2.01 pad. /CE itself is not sampled here. */
	return gpio_pin_get_dt(&gate) == (int)permit ? 0 : -EIO;
}
static int load_test(void);
static const struct bq_io io = {
	bq_gate,bq_read,bq_write,clock_ms,bq_event,load_test
};

bool t20_read_snapshot(struct t20_snapshot *out)
{
	k_spinlock_key_t key = k_spin_lock(&lock);
	*out = latest;
	int64_t sample_ms = pending || expired ? -1 : stamp;
	k_spin_unlock(&lock, key);
	int64_t now = clock_ms();
	return sample_ms >= 0 && now>=sample_ms && now-sample_ms < BQ_EXPIRE;
}

bool t20_rx_allowed(void)
{
	struct t20_snapshot v;
	return t20_read_snapshot(&v) && !v.stale && !v.fault && !v.rx_shed;
}

bool t20_tx_allowed(void)
{
	struct t20_snapshot v;
	/* No RF power level is qualified yet. Keep the veto at the adapter. */
	const bool tx_calibrated = false;
	return t20_read_snapshot(&v) && !v.stale && !v.fault && !v.shedding &&
		v.status_valid && tx_calibrated;
}

static int measure_mv(void)
{
	int16_t raw;
	struct adc_sequence seq = { .buffer = &raw, .buffer_size = sizeof(raw) };
	int32_t sum = 0;

	if (!adc_ok || adc_sequence_init_dt(&cell, &seq)) return -1;
	for (int i = 0; i < 8; ++i) {
		if (adc_read_dt(&cell, &seq) || raw < 0) return -1;
		sum += raw;
	}
	return (sum * DT_PROP(USER, vbat_mv_multiplier) + 16384) / 32768;
}

static int load_test(void)
{
	/* A regulated 2 mA minimum external load is required on the fixture.
	 * Do not substitute an assumed radio or idle firmware load. */
	for (int i=0; i<20; ++i) {
		k_msleep(50);
		int mv = measure_mv();
		if (mv <= 3300 || mv > 4250 || mv >= policy.target) return -1;
	}
	return 0;
}
static void sample(void)
{
	/* Compare with the last announced policy, even when the previous
	 * snapshot is already stale or an IRQ is pending. */
	static bool old_rx;
	static bool announced;
	sample_start = clock_ms();
	int mv = measure_mv();
	bq_sample(&io, &bq, &policy, sample_start, mv, EMULATOR);
	struct t20_snapshot next = {
		.low_mv = policy.low,
		.requested_mv = policy.target,
		.register_mv = bq.configured ? 3500 + 10 * (bq.vcode & 0x7f) : 0,
		.minutes = policy.count,
		.status0 = bq.status0,
		.status1 = bq.status1,
		.status_valid = bq.status_valid,
		.fault = bq.fault,
		.flags = bq.flags,
		.trips = bq.trips,
		.stale = bq.stale,
		.shedding = bq.shedding,
		.rx_shed = bq.rx_shed,
		.off_verified = bq.off_verified,
		.enabled = bq.enabled,
	};
	int64_t now = sample_start;
	k_spinlock_key_t key = k_spin_lock(&lock);
	latest = next;
	stamp = now;
	k_spin_unlock(&lock, key);
	bool rx = t20_rx_allowed();
	if (!announced || old_rx != rx) t20_wake_radio();
	old_rx = rx;
	announced = true;
	printk("Bench profile_mA=%u trips=%x stale=%u shed=%u flags=%02x fault=%u stop_readback=%u emulator=%u target=%u register=%u status_valid=%u S0=%02x S1=%02x\n",
	       T20_CHARGE_MA, next.trips, next.stale, next.shedding, next.flags, next.fault, next.off_verified, EMULATOR, next.requested_mv, next.register_mv,
	       next.status_valid, next.status0, next.status1);
}

K_THREAD_STACK_DEFINE(t20_stack, 2048);
static struct k_thread t20_thread;
static void monitor(void *a, void *b, void *c)
{
	ARG_UNUSED(a);
	ARG_UNUSED(b);
	ARG_UNUSED(c);
	bq_boot(&io, &bq);
	/* Allow the cell divider to settle for over 10 time constants. */
	k_msleep(1000);
	for (;;) {
		sample();
		int64_t wait = sample_start + BQ_PERIOD - clock_ms();
		(void)k_sem_take(&wake,K_MSEC(wait>0 ? wait : 1));
		/* A burst of IRQs can wake us in the same uptime millisecond. */
		if (clock_ms()<=sample_start) k_msleep(1);
	}
}

/* Deliberately fail the link if the matching radio patch was omitted. */
extern bool t20_guard_linked(void);
static int t20_init(void)
{
	if (!t20_guard_linked()) return -ENODEV;
	gate_ok = gpio_is_ready_dt(&gate) && gpio_pin_configure_dt(&gate,
		GPIO_INPUT | GPIO_OUTPUT_INACTIVE) == 0;
	if (!device_is_ready(bus)) {
		printk("Bench I2C unavailable, software charging inhibit unconfirmed\n");
		return -ENODEV;
	}
	if (gpio_is_ready_dt(&alert) && !gpio_pin_configure_dt(&alert,GPIO_INPUT)) {
		gpio_init_callback(&alert_cb,interrupt,BIT(alert.pin));
		alert_ok = !gpio_add_callback(alert.port,&alert_cb) &&
			!gpio_pin_interrupt_configure_dt(&alert,GPIO_INT_EDGE_TO_ACTIVE);
	}
	adc_ok = adc_is_ready_dt(&cell) && adc_channel_setup_dt(&cell) == 0;
	k_thread_create(&t20_thread, t20_stack, K_THREAD_STACK_SIZEOF(t20_stack),
			monitor, NULL, NULL, NULL, K_PRIO_PREEMPT(5), 0, K_NO_WAIT);
	return 0;
}
SYS_INIT(t20_init, APPLICATION, 90);
