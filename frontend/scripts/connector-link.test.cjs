const test = require("node:test");
const assert = require("node:assert/strict");
const { load, render, native, shared, act, deferred, plain } = require("./helpers/render-feature.cjs");
const errors = load("shared/api/errors.ts"), theme = load("shared/theme.ts");
const model = load("features/sessions/model.ts", { "@/shared/api/errors": errors });
const day = model.shiftDate(model.riyadhDate(), 3);
async function screenWith(t, link, session = { token: "T" }, mod) {
  const calls = [], routes = [];
  mod ??= load("features/sessions/CreateSessionScreen.tsx", {
    "react-native": native, "expo-image": { Image: "Image" },
    "expo-router": { router: { replace: r => routes.push(r), push: r => routes.push(r) } },
    "react-native-safe-area-context": { SafeAreaView: "SafeAreaView" },
    "@/features/auth": { loadSession: async () => session.current ?? (session.token ? session : null) }, "@/shared/components": shared,
    "@/shared/api/config": { USE_MOCK: false }, "@/shared/api/errors": errors, "@/shared/theme": theme,
    "./model": model, "./components/SessionChrome": { SessionHeader: "Header", SessionIcon: "Icon" },
    "./components/SessionEditors": { SessionEditors: "Editors" }, "./components/SessionLayout": { SessionFooter: "Footer", room: {} },
    "./api/create": { createSession: (token, body) => { const p = deferred(); calls.push({ token, body, ...p }); return p.promise; } },
  });
  const React = require("react");
  const s = await render(mod.CreateSessionScreen, link); t.after(() => s.close());
  const submit = () => s.root.findAllByType("Pressable").find(x => ["إنشاء الجلسة", "تسجيل الدخول لإنشاء الجلسة"].includes(x.props.accessibilityLabel));
  return { s, submit, calls, routes, mod, editors: () => s.root.findByType("Editors").props };
}
const link = { connectorRef: "A".repeat(22), district: "00100001141", districtName: "العليا", date: day, time: "21:15" };
test("a link fills the screen and its ref is sent", async t => {
  const h = await screenWith(t, link);
  assert.equal(h.editors().date, day); assert.equal(h.editors().time, "21:15");
  assert.ok(h.s.root.findAll(x => JSON.stringify(x.props.children ?? "", (k, v) => k.startsWith("_") ? undefined : v)?.includes("العليا، الرياض")).length);
  await act(async () => { h.submit().props.onPress(); });
  assert.deepEqual(plain(h.calls[0].body.connector_ref), link.connectorRef);
  assert.equal(h.calls[0].body.starts_at, `${day}T21:15:00+03:00`);
  assert.equal(h.calls[0].body.district, "00100001141");
});

test("a new conversation does not inherit a pending sign-in draft", async t => {
  const session = { current: null };
  const h = await screenWith(t, link, session);
  await act(async () => { await h.submit().props.onPress(); });
  await act(async () => { await h.submit().props.onPress(); });
  session.current = { token: "T" };
  const other = { ...link, connectorRef: "B".repeat(22), district: "002", districtName: "الملقا", time: "19:10" };
  const next = await screenWith(t, other, session, h.mod);
  assert.equal(next.editors().time, "19:10");
  await act(async () => { next.submit().props.onPress(); });
  assert.equal(h.calls[0].body.connector_ref, other.connectorRef);
  assert.equal(h.calls[0].body.district, "002");
});

test("malformed dates and repeated parameters cannot crash the form", async t => {
  for (const bad of [
    { date: "nope", time: "29:80" },
    { date: "2026-02-30", time: ["20:30", "21:00"], district: ["001", "002"] },
  ]) {
    const h = await screenWith(t, { ...link, ...bad });
    assert.equal(h.editors().date, model.shiftDate(model.riyadhDate(), 1));
    assert.equal(h.editors().time, "20:30");
    assert.ok(h.s.root.findAll(x => x.props.accessibilityRole === "alert").length);
  }
});

test("an invalid connector reference cannot silently create an unlinked outing", async t => {
  for (const connectorRef of ["short", [link.connectorRef, "B".repeat(22)]]) {
    const h = await screenWith(t, { ...link, connectorRef });
    assert.equal(h.submit().props.disabled, true);
    await act(async () => { await h.submit().props.onPress(); });
    assert.equal(h.calls.length, 0);
  }
});

test("editing the meeting time keeps the connector association", async t => {
  const h = await screenWith(t, link);
  await act(async () => { h.editors().onTime("18:00"); });
  await act(async () => { h.submit().props.onPress(); });
  assert.equal(h.calls[0].body.starts_at, `${day}T18:00:00+03:00`);
  assert.equal(h.calls[0].body.connector_ref, link.connectorRef);
});

test("successful creation consumes the pending sign-in draft", async t => {
  const session = { current: null };
  const h = await screenWith(t, link, session);
  await act(async () => { await h.submit().props.onPress(); });
  await act(async () => { await h.submit().props.onPress(); });
  session.current = { token: "T" };
  const back = await screenWith(t, {}, session, h.mod);
  await act(async () => { back.submit().props.onPress(); });
  await act(async () => { h.calls[0].resolve({ outing_id: "one", invite_code: "ABCD", invite_url: null, status: "invite" }); });
  const next = await screenWith(t, {}, session, h.mod);
  await act(async () => { next.editors().onDistrict({ id: "001", name_ar: "الملقا" }); });
  await act(async () => { next.submit().props.onPress(); });
  assert.equal("connector_ref" in h.calls[1].body, false);
});
test("no link: no ref is sent", async t => {
  const h = await screenWith(t, {});
  await act(async () => { h.editors().onDistrict({ id: "001", name_ar: "الملقا" }); });
  await act(async () => { h.submit().props.onPress(); });
  assert.equal("connector_ref" in h.calls[0].body, false);
});
test("the ref survives signing in", async t => {
  const session = { current: null };
  const h = await screenWith(t, link, session);
  await act(async () => { await h.submit().props.onPress(); });
  await act(async () => { await h.submit().props.onPress(); });
  assert.equal(h.routes[0].pathname, "/login");
  session.current = { token: "T" };
  const back = await screenWith(t, {}, session, h.mod);
  await act(async () => { back.submit().props.onPress(); });
  assert.equal(h.calls[0].body.connector_ref, link.connectorRef);
  assert.equal(h.calls[0].body.district, "00100001141");
});
