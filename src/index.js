export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    if (url.pathname === "/health") {
      return Response.json({ ok: true });
    }

    return new Response("sites.hwmnbn.me is up.", {
      headers: { "content-type": "text/plain; charset=utf-8" },
    });
  },
};
