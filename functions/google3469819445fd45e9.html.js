// Pages normalizes .html assets. Serve the original bytes at Google's exact URL.
export async function onRequest({ request, env, next }) {
  if (request.method !== "GET" && request.method !== "HEAD") return next();
  const assetUrl = new URL("/google3469819445fd45e9", request.url);
  return env.ASSETS.fetch(new Request(assetUrl, { method: request.method }));
}\n