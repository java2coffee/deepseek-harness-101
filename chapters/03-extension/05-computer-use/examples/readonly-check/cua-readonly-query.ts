// Run this program inside DSH's cua_run_code tool. This example is read-only:
// it asks the platform for capabilities and does not select, screenshot, or
// operate any application.
const caps = await cua.getCapabilities();
inspect(caps);
