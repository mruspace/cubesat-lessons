// Runs only when no file matches the address. Sends the bare domain and the
// old lesson.mru.space links to the lesson.
const TO = { "/": "/lesson", "/instructor": "/lesson/instructor", "/telemetry.csv": "/lesson/telemetry.csv" };

export default {
  fetch(request) {
    const path = TO[new URL(request.url).pathname];
    return path
      ? Response.redirect("https://cubesatsim.mru.space" + path, 302)
      : new Response("Not found", { status: 404 });
  },
};
