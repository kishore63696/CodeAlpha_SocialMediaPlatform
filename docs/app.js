const STORAGE_KEY = "pulsenet_demo_state_v1";

function defaultState() {
  return {
    me: "maya",
    users: {
      maya: { username: "maya", name: "Maya Chen", initials: "MC", bio: "Full-stack dev building clean tools & coffee lovers club.", location: "Seattle, WA", website: "https://github.com/kishore63696", color: "#6366f1", verified: true },
      alex: { username: "alex", name: "Alex Rivera", initials: "AR", bio: "UI/UX designer exploring micro-interactions & design systems.", location: "Austin, TX", website: "", color: "#0ea5e9", verified: true },
      priya: { username: "priya", name: "Priya Nair", initials: "PN", bio: "Python backend engineer • Open source contributor • Runner.", location: "Bengaluru, IN", website: "", color: "#10b981", verified: false },
      liam: { username: "liam", name: "Liam Brooks", initials: "LB", bio: "Tech photographer & indie hacker sharing weekly builds.", location: "Toronto, CA", website: "", color: "#f43f5e", verified: false },
    },
    follows: [
      ["maya", "alex"], ["maya", "priya"],
      ["alex", "maya"], ["alex", "priya"],
      ["priya", "maya"], ["liam", "maya"], ["liam", "alex"],
    ],
    posts: [
      { id: 1, author: "maya", content: "Just shipped my CodeAlpha Task 2 social media platform using Django, SQLite, and vanilla JS! Features live likes, instant comments, user profiles, and a follow graph. #webdev #django #codealpha", image: "./images/launch-pulsenet.png", likes: ["alex", "priya", "liam"], createdAt: "2h ago", comments: [{ id: 1, author: "alex", content: "Super clean UI! Love the instant like animations.", time: "1h ago" }, { id: 2, author: "priya", content: "Congrats on the launch! Are you adding WebSockets next?", time: "45m ago" }] },
      { id: 2, author: "alex", content: "Design tip of the day: consistent 8px spacing, crisp contrast ratios, and generous whitespace instantly make any dashboard feel 10× calmer and more trustworthy. What's your go-to CSS rule?", image: "", likes: ["maya", "liam"], createdAt: "5h ago", comments: [{ id: 3, author: "maya", content: "100% agree — limiting font sizes to a clear 4-step scale helps too.", time: "4h ago" }] },
      { id: 3, author: "priya", content: "Morning 5K done, now diving into database indexing benchmarks in SQLite vs PostgreSQL. Reminder: always inspect your query plans before blaming the ORM!", image: "./images/db-indexing.png", likes: ["maya", "alex"], createdAt: "1d ago", comments: [{ id: 4, author: "liam", content: "select_related literally cut one of my endpoints from 40 queries to 2.", time: "20h ago" }] },
      { id: 4, author: "liam", content: "Golden hour shot from the desk setup while wrapping up side projects this weekend. Keep building small things consistently — momentum compounds faster than you think!", image: "./images/golden-desk.png", likes: ["maya", "priya"], createdAt: "2d ago", comments: [] },
    ],
    notifications: [
      { id: 1, actor: "alex", text: "commented on your post", postId: 1, read: false, time: "1h ago" },
      { id: 2, actor: "priya", text: "liked your post", postId: 1, read: false, time: "2h ago" },
      { id: 3, actor: "liam", text: "started following you", postId: null, read: false, time: "3h ago" },
    ],
    nextPostId: 5,
    nextCommentId: 5,
    nextNotifId: 4,
  };
}

let state = loadState();
let route = { page: "feed", param: null };
let feedTab = "following";
let profileTab = "posts";
let searchQuery = "";

function loadState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? { ...defaultState(), ...JSON.parse(raw) } : defaultState();
  } catch { return defaultState(); }
}

function saveState() {
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch {}
}

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function toast(msg) {
  const c = document.getElementById("toast-container");
  const el = document.createElement("div");
  el.className = "toast";
  el.textContent = msg;
  c.appendChild(el);
  setTimeout(() => el.remove(), 2400);
}

function isFollowing(follower, target) {
  return state.follows.some(([f, t]) => f === follower && t === target);
}

function followersCount(username) {
  return state.follows.filter(([, t]) => t === username).length;
}

function followingCount(username) {
  return state.follows.filter(([f]) => f === username).length;
}

function toggleFollow(target) {
  if (target === state.me) return;
  if (isFollowing(state.me, target)) {
    state.follows = state.follows.filter(([f, t]) => !(f === state.me && t === target));
    toast(`Unfollowed @${target}`);
  } else {
    state.follows.push([state.me, target]);
    toast(`Now following @${target}`);
  }
  saveState();
  render();
}

function renderSidebar() {
  const unread = state.notifications.filter((n) => !n.read).length;
  ["nav-notif-badge", "side-notif-badge"].forEach((id) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.textContent = unread;
    el.style.display = unread > 0 ? "inline-block" : "none";
  });
  document.getElementById("me-btn").textContent = `@${state.me}`;
  const box = document.getElementById("suggested-box");
  const candidates = Object.values(state.users).filter((u) => u.username !== state.me);
  box.innerHTML = candidates.map((u) => {
    const fol = isFollowing(state.me, u.username);
    return `<div class="suggested-item">
      <div style="display:flex;align-items:center;gap:10px;cursor:pointer;" data-open-user="${esc(u.username)}">
        <div class="avatar avatar-sm" style="background:${esc(u.color)};">${esc(u.initials)}</div>
        <div>
          <div style="font-weight:700;font-size:0.86rem;">${esc(u.name)}</div>
          <div style="font-size:0.78rem;color:var(--muted);">@${esc(u.username)} • ${followersCount(u.username)} followers</div>
        </div>
      </div>
      <button class="btn ${fol ? "btn-outline" : "btn-primary"} btn-sm" data-follow="${esc(u.username)}">${fol ? "Following" : "Follow"}</button>
    </div>`;
  }).join("");
}

function postCardHtml(p) {
  const author = state.users[p.author] || { username: p.author, name: p.author, initials: "??", color: "#6366f1", verified: false };
  const liked = p.likes.includes(state.me);
  return `<article class="card post-card">
    <div class="post-head">
      <div class="post-author" data-open-user="${esc(author.username)}">
        <div class="avatar" style="background:${esc(author.color)};">${esc(author.initials)}</div>
        <div>
          <div style="font-weight:700;">${esc(author.name)} ${author.verified ? `<span class="verified">✦</span>` : ""}</div>
          <div class="post-time">@${esc(author.username)} • ${esc(p.createdAt)}</div>
        </div>
      </div>
      ${p.author === state.me ? `<button class="btn btn-danger btn-sm" data-del-post="${p.id}">Delete</button>` : ""}
    </div>
    <p class="post-content">${esc(p.content)}</p>
    ${p.image ? `<div class="post-image"><img src="${esc(p.image)}" alt="Post media" loading="lazy" /></div>` : ""}
    <div class="post-actions">
      <button class="action-btn ${liked ? "liked" : ""}" data-like-post="${p.id}">${liked ? "♥" : "♡"} ${p.likes.length}</button>
      <span class="action-btn">💬 ${p.comments.length}</span>
    </div>
    <div class="comments-box">
      ${p.comments.map((c) => {
        const cu = state.users[c.author] || { username: c.author, initials: "??", color: "#64748b" };
        return `<div class="comment-item">
          <div class="avatar avatar-sm" style="background:${esc(cu.color)};">${esc(cu.initials)}</div>
          <div class="comment-bubble"><strong>@${esc(cu.username)}</strong> ${esc(c.content)}</div>
        </div>`;
      }).join("")}
      <form class="comment-form" data-comment-post="${p.id}">
        <input type="text" class="form-control" style="padding:7px 12px;border-radius:999px;" placeholder="Add a comment..." required />
        <button type="submit" class="btn btn-primary btn-sm">Reply</button>
      </form>
    </div>
  </article>`;
}

function renderFeed() {
  const meUser = state.users[state.me];
  const followingList = state.follows.filter(([f]) => f === state.me).map(([, t]) => t);
  const posts = feedTab === "following"
    ? state.posts.filter((p) => p.author === state.me || followingList.includes(p.author))
    : state.posts;

  return `
    <div class="tabs">
      <button class="tab ${feedTab === "following" ? "active" : ""}" data-tab="following">Following</button>
      <button class="tab ${feedTab === "explore" ? "active" : ""}" data-tab="explore">Explore</button>
    </div>
    <div class="card" style="margin-bottom:18px;">
      <form id="composer-form">
        <div style="display:flex;gap:12px;align-items:flex-start;">
          <div class="avatar" style="background:${esc(meUser.color)};">${esc(meUser.initials)}</div>
          <div style="flex:1;">
            <textarea id="composer-text" class="form-control" rows="3" placeholder="Share an update, idea, or project milestone..." required></textarea>
            <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-top:10px;">
              <label style="font-size:0.84rem;color:var(--muted);cursor:pointer;">
                📎 Image: <input id="composer-img" type="file" accept="image/*" style="font-size:0.8rem;" />
              </label>
              <button type="submit" class="btn btn-primary">Publish Post</button>
            </div>
          </div>
        </div>
      </form>
    </div>
    ${posts.length ? posts.map(postCardHtml).join("") : `<div class="card" style="text-align:center;padding:36px;color:var(--muted);">No posts yet. Follow more people or switch to Explore!</div>`}`;
}

function renderProfile(username) {
  const u = state.users[username] || state.users[state.me];
  const isMe = u.username === state.me;
  const fol = isFollowing(state.me, u.username);
  const posts = profileTab === "likes"
    ? state.posts.filter((p) => p.likes.includes(u.username))
    : state.posts.filter((p) => p.author === u.username);

  return `
    <div class="card" style="margin-bottom:18px;">
      <div class="profile-banner" style="background:linear-gradient(125deg, ${esc(u.color)}, #0f172a);"></div>
      <div class="profile-top">
        <div class="avatar avatar-lg" style="background:${esc(u.color)};">${esc(u.initials)}</div>
        ${isMe
          ? `<button class="btn btn-outline btn-sm" id="edit-profile-btn">Edit Profile</button>`
          : `<button class="btn ${fol ? "btn-outline" : "btn-primary"} btn-sm" data-follow="${esc(u.username)}">${fol ? "Following" : "Follow"}</button>`}
      </div>
      <h2 style="font-size:1.35rem;">${esc(u.name)} ${u.verified ? `<span class="verified">✦</span>` : ""}</h2>
      <div style="color:var(--muted);font-size:0.9rem;margin-bottom:8px;">@${esc(u.username)}</div>
      ${u.bio ? `<p style="margin-bottom:8px;">${esc(u.bio)}</p>` : ""}
      <div style="display:flex;flex-wrap:wrap;gap:14px;font-size:0.84rem;color:var(--muted);">
        ${u.location ? `<span>📍 ${esc(u.location)}</span>` : ""}
        ${u.website ? `<a href="${esc(u.website)}" target="_blank" rel="noopener" style="color:var(--primary);">🔗 ${esc(u.website)}</a>` : ""}
      </div>
      <div class="profile-stats">
        <div><strong>${state.posts.filter((p) => p.author === u.username).length}</strong> <span>Posts</span></div>
        <div><strong>${followersCount(u.username)}</strong> <span>Followers</span></div>
        <div><strong>${followingCount(u.username)}</strong> <span>Following</span></div>
      </div>
    </div>
    <div class="tabs">
      <button class="tab ${profileTab === "posts" ? "active" : ""}" data-ptab="posts">Posts</button>
      <button class="tab ${profileTab === "likes" ? "active" : ""}" data-ptab="likes">Liked Posts</button>
    </div>
    ${posts.length ? posts.map(postCardHtml).join("") : `<div class="card" style="text-align:center;padding:34px;color:var(--muted);">Nothing here yet.</div>`}`;
}

function renderSearch() {
  const q = searchQuery.toLowerCase();
  const matchedUsers = q ? Object.values(state.users).filter((u) => `${u.name} ${u.username} ${u.bio}`.toLowerCase().includes(q)) : Object.values(state.users);
  const matchedPosts = q ? state.posts.filter((p) => `${p.content} ${p.author}`.toLowerCase().includes(q)) : state.posts;
  return `
    <div class="card" style="margin-bottom:16px;">
      <form id="inline-search" style="display:flex;gap:10px;">
        <input id="inline-q" class="form-control" value="${esc(searchQuery)}" placeholder="Search users, captions, or #hashtags..." />
        <button class="btn btn-primary" type="submit">Search</button>
      </form>
    </div>
    <h3 style="margin-bottom:10px;">People (${matchedUsers.length})</h3>
    <div class="card" style="margin-bottom:18px;">
      ${matchedUsers.map((u) => `<div class="suggested-item">
        <div style="display:flex;align-items:center;gap:10px;cursor:pointer;" data-open-user="${esc(u.username)}">
          <div class="avatar avatar-sm" style="background:${esc(u.color)};">${esc(u.initials)}</div>
          <div><strong>${esc(u.name)}</strong><div style="font-size:0.8rem;color:var(--muted);">@${esc(u.username)} • ${esc(u.bio)}</div></div>
        </div>
        <span style="font-size:0.8rem;color:var(--muted);">${followersCount(u.username)} followers</span>
      </div>`).join("") || `<p style="color:var(--muted);">No matching people.</p>`}
    </div>
    <h3 style="margin-bottom:10px;">Posts (${matchedPosts.length})</h3>
    ${matchedPosts.map(postCardHtml).join("") || `<div class="card" style="color:var(--muted);">No matching posts.</div>`}`;
}

function renderNotifications() {
  state.notifications.forEach((n) => { n.read = true; });
  saveState();
  return `<div class="card">
    <h2 style="margin-bottom:14px;">Notifications</h2>
    ${state.notifications.map((n) => {
      const a = state.users[n.actor] || { username: n.actor, initials: "??", color: "#6366f1" };
      return `<div class="suggested-item">
        <div style="display:flex;align-items:center;gap:10px;">
          <div class="avatar avatar-sm" style="background:${esc(a.color)};">${esc(a.initials)}</div>
          <div><strong style="cursor:pointer;" data-open-user="${esc(a.username)}">@${esc(a.username)}</strong> ${esc(n.text)}
            <div style="font-size:0.78rem;color:var(--muted);">${esc(n.time)}</div>
          </div>
        </div>
      </div>`;
    }).join("")}
  </div>`;
}

function openEditProfile() {
  const u = state.users[state.me];
  const root = document.getElementById("modal-root");
  root.innerHTML = `<div class="modal-backdrop" id="ep-bg"><div class="modal">
    <h2 style="margin-bottom:12px;">Edit Profile</h2>
    <form id="ep-form">
      <div class="form-group"><label>Display Name</label><input id="ep-name" class="form-control" value="${esc(u.name)}" required /></div>
      <div class="form-group"><label>Bio</label><textarea id="ep-bio" class="form-control" rows="3">${esc(u.bio)}</textarea></div>
      <div class="form-group"><label>Location</label><input id="ep-loc" class="form-control" value="${esc(u.location)}" /></div>
      <div class="form-group"><label>Accent Color</label><input id="ep-col" type="color" class="form-control" value="${esc(u.color)}" style="height:42px;padding:4px;" /></div>
      <div style="display:flex;gap:10px;margin-top:14px;">
        <button type="submit" class="btn btn-primary" style="flex:1;">Save</button>
        <button type="button" id="ep-cancel" class="btn btn-outline">Cancel</button>
      </div>
    </form>
  </div></div>`;
  document.getElementById("ep-cancel").onclick = () => { root.innerHTML = ""; };
  document.getElementById("ep-bg").onclick = (e) => { if (e.target.id === "ep-bg") root.innerHTML = ""; };
  document.getElementById("ep-form").onsubmit = (e) => {
    e.preventDefault();
    u.name = document.getElementById("ep-name").value.trim();
    u.bio = document.getElementById("ep-bio").value.trim();
    u.location = document.getElementById("ep-loc").value.trim();
    u.color = document.getElementById("ep-col").value;
    saveState();
    root.innerHTML = "";
    toast("Profile updated!");
    render();
  };
}

function bindEvents() {
  document.querySelectorAll("[data-open-user]").forEach((el) => el.onclick = () => {
    route = { page: "profile", param: el.dataset.openUser };
    profileTab = "posts";
    render();
  });
  document.querySelectorAll("[data-follow]").forEach((el) => el.onclick = () => toggleFollow(el.dataset.follow));
  document.querySelectorAll("[data-tab]").forEach((el) => el.onclick = () => { feedTab = el.dataset.tab; render(); });
  document.querySelectorAll("[data-ptab]").forEach((el) => el.onclick = () => { profileTab = el.dataset.ptab; render(); });

  document.querySelectorAll("[data-like-post]").forEach((el) => el.onclick = () => {
    const p = state.posts.find((x) => x.id === Number(el.dataset.likePost));
    if (!p) return;
    if (p.likes.includes(state.me)) p.likes = p.likes.filter((u) => u !== state.me);
    else p.likes.push(state.me);
    saveState();
    render();
  });

  document.querySelectorAll("[data-del-post]").forEach((el) => el.onclick = () => {
    if (!confirm("Delete this post?")) return;
    state.posts = state.posts.filter((x) => x.id !== Number(el.dataset.delPost));
    saveState();
    toast("Post deleted.");
    render();
  });

  document.querySelectorAll("[data-comment-post]").forEach((form) => form.onsubmit = (e) => {
    e.preventDefault();
    const input = form.querySelector("input");
    const txt = input.value.trim();
    if (!txt) return;
    const p = state.posts.find((x) => x.id === Number(form.dataset.commentPost));
    if (!p) return;
    p.comments.push({ id: state.nextCommentId++, author: state.me, content: txt, time: "Just now" });
    saveState();
    toast("Comment added!");
    render();
  });

  const comp = document.getElementById("composer-form");
  if (comp) comp.onsubmit = (e) => {
    e.preventDefault();
    const content = document.getElementById("composer-text").value.trim();
    const fileInput = document.getElementById("composer-img");
    if (!content) return;
    const finish = (imgData) => {
      state.posts.unshift({ id: state.nextPostId++, author: state.me, content, image: imgData || "", likes: [], comments: [], createdAt: "Just now" });
      saveState();
      toast("Post published!");
      render();
    };
    if (fileInput.files && fileInput.files[0]) {
      const reader = new FileReader();
      reader.onload = () => finish(reader.result);
      reader.readAsDataURL(fileInput.files[0]);
    } else finish("");
  };

  const inline = document.getElementById("inline-search");
  if (inline) inline.onsubmit = (e) => { e.preventDefault(); searchQuery = document.getElementById("inline-q").value.trim(); render(); };

  const ep = document.getElementById("edit-profile-btn");
  if (ep) ep.onclick = openEditProfile;
}

function render() {
  renderSidebar();
  const app = document.getElementById("app");
  if (route.page === "profile") app.innerHTML = renderProfile(route.param || state.me);
  else if (route.page === "search") app.innerHTML = renderSearch();
  else if (route.page === "notifications") app.innerHTML = renderNotifications();
  else app.innerHTML = renderFeed();

  document.querySelectorAll(".sidebar-link[data-nav]").forEach((el) => {
    const key = el.dataset.nav;
    const active = (route.page === "feed" && ((key === "feed" && feedTab === "following") || (key === "explore" && feedTab === "explore")))
      || (route.page === key);
    el.classList.toggle("active", active);
  });
  bindEvents();
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-nav]").forEach((el) => el.onclick = (e) => {
    e.preventDefault();
    const target = el.dataset.nav;
    if (target === "explore") { feedTab = "explore"; route = { page: "feed", param: null }; }
    else if (target === "feed") { feedTab = "following"; route = { page: "feed", param: null }; }
    else if (target === "profile") { route = { page: "profile", param: state.me }; }
    else { route = { page: target, param: null }; }
    render();
  });
  document.getElementById("me-btn").onclick = () => { route = { page: "profile", param: state.me }; render(); };
  document.getElementById("search-form").onsubmit = (e) => {
    e.preventDefault();
    searchQuery = document.getElementById("search-input").value.trim();
    route = { page: "search", param: null };
    render();
  };
  document.getElementById("reset-btn").onclick = () => {
    if (!confirm("Reset PulseNet demo data?")) return;
    state = defaultState();
    saveState();
    toast("Demo data reset.");
    render();
  };
  render();
});
