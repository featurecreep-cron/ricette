/** The app's root path (PUBLIC_URL's sub-path) as the server declared it in <base>, ending in "/". */
export function appBasePath(doc: Document): string {
  const href = doc.querySelector("base")?.getAttribute("href");
  if (!href) return "/";
  const path = new URL(href, "http://base.invalid").pathname;
  return path.endsWith("/") ? path : `${path}/`;
}

/** Django's CSRF token, which the server sets in a cookie that scripts may read. */
export function csrfToken(doc: Document = document): string {
  const match = doc.cookie.split("; ").find((c) => c.startsWith("csrftoken="));
  return match ? decodeURIComponent(match.slice("csrftoken=".length)) : "";
}
