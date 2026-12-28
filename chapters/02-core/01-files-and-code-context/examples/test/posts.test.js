import test from "node:test";
import assert from "node:assert/strict";
import { postPath, tagId } from "../src/posts.js";

test("builds a post path from a title", () => {
  assert.equal(postPath("Hello World"), "/posts/hello-world");
});

test("builds a tag id from a label", () => {
  assert.equal(tagId("DeepSeek Harness"), "tag-deepseek-harness");
});
