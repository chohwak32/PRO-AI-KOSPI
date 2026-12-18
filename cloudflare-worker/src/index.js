const STREAMLIT_ORIGIN = "https://chohwak32-pro-ai-kospi-app-ovo39e.streamlit.app";
const ADS_TXT = "google.com, pub-5984522447573948, DIRECT, f08c47fec0942fa0\n";

export default {
  async fetch(request) {
    const url = new URL(request.url);

    if (url.pathname === "/ads.txt") {
      return new Response(ADS_TXT, {
        status: 200,
        headers: {
          "content-type": "text/plain; charset=utf-8",
          "cache-control": "public, max-age=3600",
          "x-content-type-options": "nosniff"
        }
      });
    }

    const destination = new URL(url.pathname + url.search, STREAMLIT_ORIGIN);
    return Response.redirect(destination.toString(), 302);
  }
};
