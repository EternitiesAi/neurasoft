// discovery (12-03): www.neurasoft.us and neurasoft.us are one site. www answers with a permanent redirect to the apex, the
// path and query kept, so search engines index one host. every other request passes through unchanged.
export async function onRequest(context) {
  const url = new URL(context.request.url);
  if (url.hostname === 'www.neurasoft.us') {
    url.hostname = 'neurasoft.us';
    return Response.redirect(url.toString(), 301);
  }
  return context.next();
}
