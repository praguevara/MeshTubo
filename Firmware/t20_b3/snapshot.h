/* SPDX-License-Identifier: MIT */
#pragma once
#include <stdbool.h>
#include <stdint.h>

struct t20_snapshot {
	uint16_t low_mv, requested_mv, register_mv, minutes;
	uint8_t status0, status1, fault;
	bool status_valid, off_verified, enabled, shedding, rx_shed, stale;
	uint32_t trips;
	uint8_t flags;
};

#ifdef __cplusplus
extern "C"
#endif
bool t20_read_snapshot(struct t20_snapshot *out);

#ifdef __cplusplus
extern "C"
#endif
bool t20_tx_allowed(void);

#ifdef __cplusplus
extern "C"
#endif
bool t20_rx_allowed(void);
