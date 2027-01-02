/* Fetch helpers for the FastAPI service. The backend URL can be changed in the UI. */
(function () {
  const DEFAULT_BASE = "http://127.0.0.1:8000";
  const getBase = () => (localStorage.getItem("fieldnotes-api-base") || DEFAULT_BASE).replace(/\/$/, "");

  async function request(path, options = {}) {
    const headers = new Headers(options.headers || {});
    if (options.body && !(options.body instanceof FormData) && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
    const token = localStorage.getItem("fieldnotes-token");
    if (token) headers.set("Authorization", `Bearer ${token}`);
    let response;
    try {
      response = await fetch(`${getBase()}${path}`, { ...options, headers });
    } catch (error) {
      const failure = new Error("Could not reach the API. Check that FastAPI is running and the backend URL is correct.");
      failure.status = 0; failure.cause = error; throw failure;
    }
    let data = null;
    const raw = await response.text();
    if (raw) { try { data = JSON.parse(raw); } catch { data = raw; } }
    if (!response.ok) {
      const detail = data && typeof data === "object" ? data.detail : data;
      const error = new Error(formatDetail(detail) || `Request failed (${response.status}).`);
      error.status = response.status; error.data = data; throw error;
    }
    return data;
  }

  function formatDetail(detail) {
    if (Array.isArray(detail)) return detail.map(item => `${item.loc?.slice(1).join(" → ") || "Field"}: ${item.msg}`).join(" · ");
    if (typeof detail === "string") return detail;
    return "";
  }

  const api = {
    getBase,
    setBase(value) { localStorage.setItem("fieldnotes-api-base", value.replace(/\/$/, "")); },
    async login(email, password) {
      const body = new URLSearchParams({ username: email, password });
      return request("/login", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body });
    },
    register(email, password) { return request("/users/", { method: "POST", body: JSON.stringify({ email, password }) }); },
    getUser(id) { return request(`/users/${encodeURIComponent(id)}`); },
    listPosts({ search = "", skip = 0, limit = 10 } = {}) {
      const params = new URLSearchParams({ limit: String(limit), skip: String(skip), search });
      return request(`/posts/?${params}`);
    },
    getPost(id) { return request(`/posts/${encodeURIComponent(id)}`); },
    createPost(post) { return request("/posts/", { method: "POST", body: JSON.stringify(post) }); },
    updatePost(id, post) { return request(`/posts/${encodeURIComponent(id)}`, { method: "PUT", body: JSON.stringify(post) }); },
    deletePost(id) { return request(`/posts/${encodeURIComponent(id)}`, { method: "DELETE" }); },
    vote(postId, dir) { return request("/Vote/", { method: "POST", body: JSON.stringify({ post_id: Number(postId), dir }) }); },
    async check() { return request("/openapi.json"); }
  };
  window.FieldnotesAPI = api;
})();
