import { slugify } from "./slugify.js";

export function postPath(title) {
  return `/posts/${slugify(title)}`;
}

export function tagId(label) {
  return `tag-${slugify(label)}`;
}
