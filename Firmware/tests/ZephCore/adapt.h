#define TELEM_PERM_BASE         0x01   // 'base' permission includes battery
#define TELEM_PERM_LOCATION     0x02
#define TELEM_PERM_ENVIRONMENT  0x04   // permission to access environment sensors
#define TELEM_CHANNEL_SELF   1   // LPP data channel for 'self' device
#define PERM_ACL_ROLE_MASK     3   // lower 2 bits
#define PERM_ACL_GUEST         0
#define MAX_PACKET_PAYLOAD  184
struct Sensors {void querySensors(uint8_t requester_permissions, CayenneLPP &telemetry){
if (requester_permissions & TELEM_PERM_ENVIRONMENT) {

		struct t20_snapshot v;
		if (t20_read_snapshot(&v)) {
			telemetry.addGenericSensor(26, v.fault);
			telemetry.addGenericSensor(27, v.off_verified ? 1 : (v.enabled ? 2 : 0));
			if (v.minutes) {
				telemetry.addVoltage(20, v.low_mv / 1000.0f);
				telemetry.addVoltage(21, v.requested_mv / 1000.0f);
				telemetry.addGenericSensor(22, v.minutes);
			}
			if (v.register_mv) telemetry.addVoltage(23, v.register_mv / 1000.0f);
			if (v.status_valid) {
				telemetry.addGenericSensor(24, v.status0);
				telemetry.addGenericSensor(25, v.status1);
				telemetry.addGenericSensor(28, v.status0 & 1);
				telemetry.addGenericSensor(29, (v.status0 >> 5) & 3);
				telemetry.addGenericSensor(30, (v.status1 >> 3) & 3);
			}
		}

}}} sensors;
int reply_fake(uint8_t *reply_data,int permissions,int mask){
 uint8_t payload[5]={0,(uint8_t)mask}; Client c{permissions};auto sender=&c;
 CayenneLPP telemetry(MAX_PACKET_PAYLOAD-4);size_t max_len=184;
uint8_t perm_mask = ~(payload[1]); // NEW: first reserved byte (of 4), is now inverse mask to apply to permissions

    telemetry.reset(max_len - 4);
    telemetry.addVoltage(TELEM_CHANNEL_SELF, (float)_board.getBattMilliVolts() / 1000.0f);

    // query other sensors -- target specific
    if ((sender->permissions & PERM_ACL_ROLE_MASK) == PERM_ACL_GUEST) {
      perm_mask = 0x00;  // just base telemetry allowed
    }
    sensors.querySensors(perm_mask, telemetry);

    // This default temperature will be overridden by external sensors (if any)
    float temperature = _board.getMCUTemperature();
    if(!isnan(temperature)) { // Supported boards with built-in temperature sensor. ESP32-C3 may return NAN
      telemetry.addTemperature(TELEM_CHANNEL_SELF, temperature); // Built-in MCU Temperature
    }

    // ZEPHCORE: wake the GPS (or extend its acquire window) so the next poll
    // has a fresher fix. A server's GPS is normally asleep between its 48 h
    // time syncs. Gated like the position, so a guest cannot keep it awake.
    if ((perm_mask & TELEM_PERM_LOCATION) && gps_is_enabled()) {
      gps_request_fresh_fix();
    }

    uint8_t tlen = telemetry.getSize();
    memcpy(&reply_data[4], telemetry.getBuffer(), tlen);
    return 4 + tlen;
}
