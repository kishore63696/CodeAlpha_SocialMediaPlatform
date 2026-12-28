function getCsrfToken() {
  const m = document.cookie.match(/csrftoken=([^;]+)/);
  return m ? decodeURIComponent(m[1]) : "";
}

document.addEventListener("DOMContentLoaded", () => {
  // AJAX Like Toggle
  document.querySelectorAll(".js-like-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const url = btn.dataset.url;
      const res = await fetch(url, {
        method: "POST",
        headers: { "X-CSRFToken": getCsrfToken(), "X-Requested-With": "XMLHttpRequest" },
      });
      if (res.redirected) {
        window.location.href = res.url;
        return;
      }
      const data = await res.json();
      if (data.ok) {
        btn.classList.toggle("liked", data.liked);
        btn.querySelector(".heart").textContent = data.liked ? "♥" : "♡";
        btn.querySelector(".like-count").textContent = data.like_count;
      }
    });
  });

  // AJAX Follow Toggle
  document.querySelectorAll(".js-follow-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const url = btn.dataset.url;
      const res = await fetch(url, {
        method: "POST",
        headers: { "X-CSRFToken": getCsrfToken(), "X-Requested-With": "XMLHttpRequest" },
      });
      if (res.redirected) {
        window.location.href = res.url;
        return;
      }
      const data = await res.json();
      if (data.ok) {
        btn.textContent = data.following ? "Following" : "Follow";
        btn.classList.toggle("btn-outline", data.following);
        btn.classList.toggle("btn-primary", !data.following);
        const fc = document.getElementById("followers-count");
        if (fc) fc.textContent = data.followers_count;
      }
    });
  });

  // AJAX Comment Submit
  document.querySelectorAll(".js-comment-form").forEach((form) => {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const input = form.querySelector("input[name='content']");
      const content = input.value.trim();
      if (!content) return;
      const res = await fetch(form.action, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCsrfToken(),
          "X-Requested-With": "XMLHttpRequest",
        },
        body: JSON.stringify({ content }),
      });
      const data = await res.json();
      if (data.ok) {
        const list = document.getElementById(`comments-${form.dataset.postId}`);
        if (list) {
          const item = document.createElement("div");
          item.className = "comment-item";
          const av = document.createElement("div");
          av.className = "avatar avatar-sm";
          av.style.background = data.comment.accent_color;
          av.textContent = data.comment.initials;
          const bubble = document.createElement("div");
          bubble.className = "comment-bubble";
          const strong = document.createElement("strong");
          strong.textContent = `@${data.comment.author} `;
          const text = document.createTextNode(data.comment.content);
          bubble.appendChild(strong);
          bubble.appendChild(text);
          item.appendChild(av);
          item.appendChild(bubble);
          list.appendChild(item);
        }
        const cc = document.getElementById(`comment-count-${form.dataset.postId}`);
        if (cc) cc.textContent = data.comment_count;
        input.value = "";
      }
    });
  });
});
