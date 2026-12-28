import { formatTick } from "./src/format.js";

const label = process.argv[2] || "heartbeat";
let n = 0;
console.log(`${label} started pid=${process.pid}`);
const timer = setInterval(() => {
  n += 1;
  console.log(formatTick(label, n));
}, 1000);

function stop(signal) {
  console.log(`${label} stopping on ${signal}`);
  clearInterval(timer);
  process.exit(0);
}

process.on("SIGINT", () => stop("SIGINT"));
process.on("SIGTERM", () => stop("SIGTERM"));
