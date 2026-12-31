/* Compile-only smoke test of the portable core for Cortex-M33. */
#include "bq.h"
void arm_smoke(const struct bq_io *io, struct bq_state *s, struct t20_policy *p,
               int64_t start_ms, int mv, bool emulator)
{
	if (!s->booted) bq_boot(io,s);
	bq_sample(io,s,p,start_ms,mv,emulator);
}
