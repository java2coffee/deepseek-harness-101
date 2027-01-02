import { defineTool } from "@deepseek-ai/dsh-tools";
import Schema from "@deepseek-ai/schemastery";

import { DEFAULT_GREETING, formatGreeting } from "./src/greeting.js";

export const name = "greeting-tool";
export const inject = ["tools"];

export const Config = Schema.object({
  greeting: Schema.string().default(DEFAULT_GREETING),
});

export function apply(ctx, config) {
  ctx.tools.register(defineTool({
    name: "greet",
    description: "Greet someone by name using the configured greeting.",
    parameters: {
      name: {
        type: "string",
        required: true,
        description: "The name to greet",
      },
    },
    output: {
      schema: { type: "string" },
      render: (_args, value) => [{ type: "text", text: value }],
    },
    async execute(args) {
      return formatGreeting(args.name, config.greeting);
    },
  }));
}
