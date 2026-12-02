# U2 unit-test instructions

Use real rendered UI behavior with typed mock fetch responses plus a coordinator-run HTTP integration check against U1. Required cases: loading/ready, initial 30%, edit/submit 35%, exact request body, invalid local input with no request, server error preserving last good data, network retry, dirty/stale result, execution absence and accessible control names.

Run frontend tests, typecheck and production build. Do not treat a snapshot, a static mock or a successful build alone as proof of the real API path.
