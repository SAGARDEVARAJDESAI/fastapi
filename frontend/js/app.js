(function () {
  const $ = selector => document.querySelector(selector);
  const state = { authMode: "login", user: null, posts: [], searchTimer: null, page: 0, limit: 10 };
  const elements = {
    grid: $("#post-grid"), loading: $("#loading-state"), empty: $("#empty-state"), error: $("#posts-error"), welcome: $("#welcome-card"),
    search: $("#search-input"), postCount: $("#post-count"), results: $("#results-label"), authForm: $("#auth-form"), postForm: $("#post-form")
  };

  function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);
  }
  function showModal(id) { $("#" + id).classList.remove("hidden"); document.body.classList.add("modal-open"); setTimeout(() => $("#" + id).querySelector("input:not([type=hidden]),button")?.focus(), 30); }
  function hideModal(id) { $("#" + id).classList.add("hidden"); if (![...document.querySelectorAll(".modal-backdrop")].some(node => !node.classList.contains("hidden"))) document.body.classList.remove("modal-open"); }
  function message(node, text, kind = "error") { node.textContent = text; node.className = `form-message ${kind}`; }
  function clearMessage(node) { node.textContent = ""; node.className = "form-message hidden"; }
  function toast(text, kind = "success") {
    const node = document.createElement("div"); node.className = `toast ${kind}`; node.textContent = text; $("#toast-region").append(node); setTimeout(() => node.remove(), 3600);
  }
  function setBusy(button, busy, label) { button.disabled = busy; if (busy) { button.dataset.label = button.innerHTML; button.innerHTML = `<span class="spinner small-spinner"></span> ${label}`; } else if (button.dataset.label) { button.innerHTML = button.dataset.label; delete button.dataset.label; } }
  function apiError(error) {
    if (error.status === 401) return "Your session is invalid or expired. Please sign in again.";
    if (error.status === 403) return error.message || "You do not have permission to do that.";
    if (error.status === 422) return `Please check the submitted fields. ${error.message}`;
    if (error.status >= 500) return "The server hit an error. Please try again in a moment.";
    return error.message || "Something went wrong.";
  }
  function handleAuthFailure(error) {
    if (error.status === 401) { localStorage.removeItem("fieldnotes-token"); localStorage.removeItem("fieldnotes-user"); state.user = null; syncProfile(); }
  }
  function syncProfile() {
    const user = state.user;
    $("#profile-name").textContent = user ? `Member #${user.id}` : "Guest";
    $("#profile-email").textContent = user?.email || "Sign in to continue";
    $("#profile-avatar").textContent = user?.email?.[0]?.toUpperCase() || "?";
    $("#signout-button").classList.toggle("hidden", !user);
    elements.welcome.classList.toggle("hidden", !!user);
  }
  function setConnection(connected) {
    $("#connection-dot").classList.toggle("online", connected);
    $("#connection-label").textContent = connected ? "API connected" : "API unavailable";
  }
  function renderPosts(posts, append = false) {
    if (!append) elements.grid.innerHTML = "";
    elements.postCount.textContent = String(state.posts.length);
    $("#last-updated").textContent = `Updated ${new Intl.DateTimeFormat(undefined, { hour: "numeric", minute: "2-digit" }).format(new Date())}`;
    $("#pagination-note").textContent = `Showing ${state.posts.length} posts`;
    if (!posts.length) {
      elements.empty.classList.remove("hidden");
      $("#empty-title").textContent = elements.search.value.trim() ? "No matching posts" : "Nothing here yet";
      $("#empty-copy").textContent = elements.search.value.trim() ? "Try another search term." : "Create your first post and it will show up here.";
      $("#empty-create").classList.toggle("hidden", !!elements.search.value.trim());
      return;
    }
    elements.empty.classList.add("hidden");
    posts.forEach((post, index) => {
      const card = document.createElement("article"); card.className = "post-card"; card.style.setProperty("--card-order", append ? state.posts.length - posts.length + index : index);
      const date = post.created_at ? new Date(post.created_at) : null;
      const dateText = date && !Number.isNaN(date.valueOf()) ? new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric", year: "numeric" }).format(date) : "Date unavailable";
      const excerpt = (post.content || "").trim();
      card.innerHTML = `<div class="post-card-top"><span class="post-status ${post.published ? "published" : "draft"}"><i></i>${post.published ? "Published" : "Draft"}</span><button class="card-menu" aria-label="Post actions" title="Post actions">•••</button><div class="card-menu-pop hidden"><button data-action="edit" data-id="${post.id}">Edit post</button><button data-action="unvote" data-id="${post.id}">Remove my vote</button><button class="danger-action" data-action="delete" data-id="${post.id}">Delete post</button></div></div><button class="post-title-button" data-action="open" data-id="${post.id}"><h2>${escapeHTML(post.title)}</h2></button><p class="post-excerpt">${escapeHTML(excerpt || "No content")}</p><div class="post-card-footer"><span class="post-date"><span>◷</span> ${escapeHTML(dateText)}</span><button class="vote-button" data-action="vote" data-id="${post.id}" title="Like this post"><span>♡</span> ${Number(post.votes || 0)}</button></div>`;
      elements.grid.append(card);
    });
  }
  async function loadPosts(append = false) {
    if (!append) state.page = 0;
    if (!localStorage.getItem("fieldnotes-token")) { elements.loading.classList.add("hidden"); elements.grid.innerHTML = ""; elements.empty.classList.add("hidden"); return; }
    elements.loading.classList.remove("hidden"); elements.error.classList.add("hidden"); elements.empty.classList.add("hidden");
    try {
      const posts = await FieldnotesAPI.listPosts({ search: elements.search.value.trim(), skip: state.page * state.limit, limit: state.limit });
      const batch = Array.isArray(posts) ? posts : [];
      state.posts = append ? [...state.posts, ...batch] : batch;
      setConnection(true); elements.results.textContent = elements.search.value.trim() ? `${state.posts.length} search result${state.posts.length === 1 ? "" : "s"}` : "Your library"; renderPosts(append ? batch : state.posts, append);
      $("#load-more").classList.toggle("hidden", batch.length < state.limit);
      if (append && batch.length === 0) { elements.empty.classList.add("hidden"); return; }
    } catch (error) {
      handleAuthFailure(error); setConnection(false); elements.error.textContent = apiError(error); elements.error.classList.remove("hidden"); elements.grid.innerHTML = ""; elements.empty.classList.add("hidden");
    } finally { elements.loading.classList.add("hidden"); }
  }
  function openPostEditor(post = null) {
    clearMessage($("#post-message")); elements.postForm.reset();
    $("#post-id").value = post?.id || ""; $("#post-title").value = post?.title || ""; $("#post-content").value = post?.content || ""; $("#post-published").checked = post ? Boolean(post.published) : true;
    $("#post-modal-title").textContent = post ? "Edit post" : "Create a post"; $("#post-submit").innerHTML = post ? "Save changes <span>→</span>" : "Save post <span>→</span>"; showModal("post-modal");
  }
  async function editPost(id) {
    try { const post = await FieldnotesAPI.getPost(id); openPostEditor(post); }
    catch (error) { handleAuthFailure(error); toast(apiError(error), "error"); }
  }
  async function deletePost(id) {
    const post = state.posts.find(item => String(item.id) === String(id));
    if (!window.confirm(`Delete “${post?.title || "this post"}”? This cannot be undone.`)) return;
    try { await FieldnotesAPI.deletePost(id); toast("Post deleted."); await loadPosts(); }
    catch (error) { handleAuthFailure(error); toast(apiError(error), "error"); }
  }
  function startAuth(mode = "login") {
    state.authMode = mode; clearMessage($("#auth-message")); elements.authForm.reset();
    document.querySelectorAll(".auth-tab").forEach(tab => tab.classList.toggle("selected", tab.dataset.authMode === mode));
    $("#auth-title").textContent = mode === "login" ? "Sign in to your workspace" : "Create your account";
    $("#auth-password").autocomplete = mode === "login" ? "current-password" : "new-password";
    $("#auth-submit").innerHTML = mode === "login" ? "Sign in <span>→</span>" : "Create account <span>→</span>"; showModal("auth-modal");
  }
  async function onAuthSubmit(event) {
    event.preventDefault(); const email = $("#auth-email").value.trim(); const password = $("#auth-password").value; const submit = $("#auth-submit");
    if (!email || !$("#auth-email").validity.valid) return message($("#auth-message"), "Enter a valid email address.");
    if (!password) return message($("#auth-message"), "Enter your password.");
    clearMessage($("#auth-message")); setBusy(submit, true, state.authMode === "login" ? "Signing in" : "Creating account");
    try {
      if (state.authMode === "register") {
        const user = await FieldnotesAPI.register(email, password);
        state.authMode = "login"; $("#auth-password").value = ""; $("#auth-title").textContent = "Sign in to your workspace"; $("#auth-submit").innerHTML = "Sign in <span>→</span>";
        document.querySelectorAll(".auth-tab").forEach(tab => tab.classList.toggle("selected", tab.dataset.authMode === "login"));
        message($("#auth-message"), `Account created for ${user.email}. Sign in to continue.`, "success"); return;
      }
      const token = await FieldnotesAPI.login(email, password); localStorage.setItem("fieldnotes-token", token.access_token);
      try { state.user = await FieldnotesAPI.getUser(parseJwtUserId(token.access_token)); localStorage.setItem("fieldnotes-user", JSON.stringify(state.user)); }
      catch { state.user = { email, id: parseJwtUserId(token.access_token) }; }
      syncProfile(); hideModal("auth-modal"); toast("Welcome back."); await loadPosts();
    } catch (error) { message($("#auth-message"), error.status === 404 ? "Email or password is incorrect." : apiError(error)); }
    finally { setBusy(submit, false); }
  }
  function parseJwtUserId(token) {
    try { const payload = JSON.parse(atob(token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"))); return payload.user_id; } catch { return null; }
  }
  async function onPostSubmit(event) {
    event.preventDefault(); const title = $("#post-title").value.trim(); const content = $("#post-content").value.trim(); const id = $("#post-id").value;
    if (!title) return message($("#post-message"), "Add a title before saving.");
    if (!content) return message($("#post-message"), "Add some content before saving.");
    const submit = $("#post-submit"); clearMessage($("#post-message")); setBusy(submit, true, "Saving");
    try {
      const payload = { title, content, published: $("#post-published").checked };
      if (id) await FieldnotesAPI.updatePost(id, payload); else await FieldnotesAPI.createPost(payload);
      hideModal("post-modal"); toast(id ? "Changes saved." : "Post created."); await loadPosts();
    } catch (error) { handleAuthFailure(error); message($("#post-message"), apiError(error)); }
    finally { setBusy(submit, false); }
  }
  async function votePost(id, button, direction = 1) {
    setBusy(button, true, "Saving");
    try { await FieldnotesAPI.vote(id, direction); toast(direction === 1 ? "Your vote was added." : "Your vote was removed."); await loadPosts(); }
    catch (error) { handleAuthFailure(error); toast(error.status === 409 ? (direction === 1 ? "You have already voted on this post." : "There is no vote to remove.") : apiError(error), "error"); }
    finally { setBusy(button, false); }
  }

  elements.authForm.addEventListener("submit", onAuthSubmit); elements.postForm.addEventListener("submit", onPostSubmit);
  $("#new-post-button").addEventListener("click", () => localStorage.getItem("fieldnotes-token") ? openPostEditor() : startAuth());
  $("#welcome-signin").addEventListener("click", () => startAuth()); $("#empty-create").addEventListener("click", () => openPostEditor());
  $("#refresh-button").addEventListener("click", loadPosts);
  $("#load-more").addEventListener("click", () => { state.page += 1; loadPosts(true); });
  $("#search-input").addEventListener("input", () => { clearTimeout(state.searchTimer); state.searchTimer = setTimeout(() => { state.page = 0; loadPosts(); }, 300); });
  document.querySelectorAll("[data-close]").forEach(button => button.addEventListener("click", () => hideModal(button.dataset.close)));
  document.querySelectorAll(".modal-backdrop").forEach(modal => modal.addEventListener("click", event => { if (event.target === modal) hideModal(modal.id); }));
  document.addEventListener("keydown", event => { if (event.key === "Escape") document.querySelectorAll(".modal-backdrop:not(.hidden)").forEach(modal => hideModal(modal.id)); if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") { event.preventDefault(); elements.search.focus(); } });
  document.querySelectorAll(".auth-tab").forEach(tab => tab.addEventListener("click", () => startAuth(tab.dataset.authMode)));
  elements.grid.addEventListener("click", event => {
    const menu = event.target.closest(".card-menu");
    if (menu) { const popup = menu.nextElementSibling; document.querySelectorAll(".card-menu-pop").forEach(other => { if (other !== popup) other.classList.add("hidden"); }); popup.classList.toggle("hidden"); return; }
    const action = event.target.closest("[data-action]"); if (!action) return;
    if (action.dataset.action === "edit") editPost(action.dataset.id);
    if (action.dataset.action === "delete") deletePost(action.dataset.id);
    if (action.dataset.action === "open") editPost(action.dataset.id);
    if (action.dataset.action === "vote") votePost(action.dataset.id, action);
    if (action.dataset.action === "unvote") votePost(action.dataset.id, action, 0);
  });
  document.addEventListener("click", event => { if (!event.target.closest(".post-card-top")) document.querySelectorAll(".card-menu-pop").forEach(menu => menu.classList.add("hidden")); });
  $("#signout-button").addEventListener("click", () => { localStorage.removeItem("fieldnotes-token"); localStorage.removeItem("fieldnotes-user"); state.user = null; state.posts = []; syncProfile(); elements.grid.innerHTML = ""; elements.postCount.textContent = "0"; toast("You have signed out."); });
  $("#settings-open").addEventListener("click", () => { $("#api-url").value = FieldnotesAPI.getBase(); clearMessage($("#settings-message")); showModal("settings-modal"); });
  $("#settings-form").addEventListener("submit", async event => { event.preventDefault(); const input = $("#api-url"); if (!input.validity.valid) return message($("#settings-message"), "Enter a valid backend URL."); FieldnotesAPI.setBase(input.value.trim());
    try { await FieldnotesAPI.check(); setConnection(true); message($("#settings-message"), "Connected to FastAPI.", "success"); setTimeout(() => hideModal("settings-modal"), 650); if (localStorage.getItem("fieldnotes-token")) loadPosts(); }
    catch (error) { setConnection(false); message($("#settings-message"), apiError(error)); }
  });
  $("#menu-button").addEventListener("click", () => $("#sidebar").classList.toggle("sidebar-open"));
  $("#api-url").value = FieldnotesAPI.getBase();
  const cachedUser = localStorage.getItem("fieldnotes-user"); if (cachedUser) { try { state.user = JSON.parse(cachedUser); } catch { state.user = null; } }
  syncProfile();
  if (localStorage.getItem("fieldnotes-token")) loadPosts();
  else FieldnotesAPI.check().then(() => setConnection(true)).catch(() => setConnection(false));
})();
