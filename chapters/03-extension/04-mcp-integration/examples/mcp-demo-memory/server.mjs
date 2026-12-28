// Minimal local MCP server fixture for DSH-304. It stores only key/value
// strings in a JSON file; it has no network access and performs no inference.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { McpServer } from "@modelcontextprotocol/server";
import { serveStdio } from "@modelcontextprotocol/server/stdio";
import { z } from "zod";

const storePath = resolve(
  process.env.DSH_MCP_DEMO_STORE ?? "./data/memory.json",
);

function readStore() {
  try {
    return JSON.parse(readFileSync(storePath, "utf8"));
  } catch (error) {
    if (error && error.code === "ENOENT") return {};
    throw error;
  }
}

function writeStore(store) {
  mkdirSync(dirname(storePath), { recursive: true });
  writeFileSync(storePath, `${JSON.stringify(store, null, 2)}\n`, "utf8");
}

serveStdio(() => {
  const server = new McpServer({
    name: "dsh-mcp-demo-memory",
    version: "0.1.0",
  });

  server.registerTool(
    "remember",
    {
      title: "Remember a key/value string",
      description:
        "Store one short key/value pair in the fixture's JSON file. No model is called.",
      inputSchema: z.object({
        key: z.string().min(1).max(80),
        value: z.string().min(1).max(500),
      }),
    },
    async ({ key, value }) => {
      const store = readStore();
      store[key] = { value, updatedAt: new Date().toISOString() };
      writeStore(store);
      return {
        content: [{ type: "text", text: `Stored ${key}=${value}` }],
      };
    },
  );

  server.registerTool(
    "recall",
    {
      title: "Recall a key",
      description:
        "Read one key from the fixture's JSON file. Returns an explicit not-found result.",
      inputSchema: z.object({
        key: z.string().min(1).max(80),
      }),
    },
    async ({ key }) => {
      const record = readStore()[key];
      return {
        content: [{
          type: "text",
          text: record
            ? `Recalled ${key}=${record.value}`
            : `Not found: ${key}`,
        }],
      };
    },
  );

  return server;
});
