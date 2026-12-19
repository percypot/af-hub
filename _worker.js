// AF Hub: serves this repo's main branch from GitHub with correct file types.
const REPO = "https://raw.githubusercontent.com/percypot/af-hub/main";
const TYPES = {html:"text/html; charset=utf-8",json:"application/json; charset=utf-8",md:"text/markdown; charset=utf-8",txt:"text/plain; charset=utf-8",js:"text/javascript; charset=utf-8",css:"text/css; charset=utf-8",py:"text/plain; charset=utf-8",sh:"text/plain; charset=utf-8",bat:"text/plain; charset=utf-8",png:"image/png",jpg:"image/jpeg",jpeg:"image/jpeg",gif:"image/gif",webp:"image/webp",mp4:"video/mp4",docx:"application/vnd.openxmlformats-officedocument.wordprocessingml.document"};
export default {
  async fetch(request) {
    if (request.method !== "GET" && request.method !== "HEAD") return new Response("Method not allowed", {status: 405});
    const url = new URL(request.url);
    let path = url.pathname;
    if (path === "/" || path === "") path = "/index.html";
    if (path.endsWith("/")) path += "index.html";
    const fwd = {};
    const range = request.headers.get("Range");
    if (range) fwd["Range"] = range;
    const r = await fetch(REPO + path, {headers: fwd, cf: {cacheTtl: 60, cacheEverything: true}});
    if (r.status === 404) return new Response("Not found", {status: 404, headers: {"Access-Control-Allow-Origin": "*"}});
    const ext = path.split(".").pop().toLowerCase();
    const h = new Headers();
    h.set("Content-Type", TYPES[ext] || "application/octet-stream");
    h.set("Access-Control-Allow-Origin", "*");
    h.set("Cache-Control", path.endsWith("manifest.json") || path.endsWith("index.html") ? "no-cache" : "public, max-age=300");
    h.set("X-Robots-Tag", "noindex");
    for (const k of ["Content-Length", "Content-Range", "Accept-Ranges", "ETag"]) { const v = r.headers.get(k); if (v) h.set(k, v); }
    return new Response(request.method === "HEAD" ? null : r.body, {status: r.status, headers: h});
  }
};
