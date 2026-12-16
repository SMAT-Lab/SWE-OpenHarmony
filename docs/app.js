(function () {
  let allEntries = [];
  let totalSpecs = 70;
  let totalPoints = 301;
  let activeAgent = "all";
  let sortKey = "points_pct";
  let sortAsc = false;

  const tbody = document.getElementById("leaderboard-body");

  function renderTable() {
    const filtered = allEntries.filter(
      (e) => activeAgent === "all" || e.agent === activeAgent
    );

    const sorted = [...filtered].sort((a, b) => {
      const diff = a[sortKey] - b[sortKey];
      if (diff !== 0) return sortAsc ? diff : -diff;
      return b.full_resolved - a.full_resolved;
    });

    if (!sorted.length) {
      tbody.innerHTML =
        '<tr><td colspan="8" style="text-align:center;color:#64748b;">No matching entries.</td></tr>';
      return;
    }

    tbody.innerHTML = sorted
      .map((e, idx) => {
        const rank = idx + 1;
        const rankClass = rank <= 3 ? `rank-${rank}` : "";
        const fullPct = ((e.full_resolved / totalSpecs) * 100).toFixed(1);
        const agentClass =
          e.agent === "OpenCode" ? "agent-opencode" : "agent-pi";
        const ndBfTf = `${e.no_diff} / ${e.build_failure} / ${e.compiled_incomplete}`;
        const tokens = `${e.tokens_non_cache_m.toFixed(3)} / ${e.tokens_cache_m.toFixed(3)} / ${e.tokens_output_m.toFixed(3)}`;

        return `
          <tr>
            <td><span class="rank-badge ${rankClass}">${rank}</span></td>
            <td class="model-name">${e.model}</td>
            <td><span class="agent-tag ${agentClass}">${e.agent}</span></td>
            <td class="num bar-cell">
              <div class="mini-bar-wrap">
                <span><strong>${e.points_passed}</strong> <span style="color:#64748b">(${e.points_pct.toFixed(1)}%)</span></span>
                <div class="mini-bar-bg"><div class="mini-bar-fill" style="width:${Math.min(100, e.points_pct * 2)}%"></div></div>
              </div>
            </td>
            <td class="num bar-cell">
              <div class="mini-bar-wrap">
                <span><strong>${e.full_resolved}</strong> <span style="color:#64748b">(${fullPct}%)</span></span>
                <div class="mini-bar-bg"><div class="mini-bar-fill full" style="width:${Math.min(100, Number(fullPct) * 3)}%"></div></div>
              </div>
            </td>
            <td class="num mono">${ndBfTf}</td>
            <td class="num mono">${tokens}</td>
            <td class="num mono">${e.avg_sec.toFixed(1)}s</td>
          </tr>
        `;
      })
      .join("");
  }

  // Load leaderboard JSON
  fetch("data/leaderboard.json")
    .then((res) => res.json())
    .then((data) => {
      allEntries = data.entries || [];
      totalSpecs = data.total_specs || 70;
      totalPoints = data.total_points || 301;
      renderTable();
    })
    .catch(() => {
      tbody.innerHTML =
        '<tr><td colspan="8" style="text-align:center;color:#dc2626;">Failed to load leaderboard data.</td></tr>';
    });

  // Agent filter pills
  document.querySelectorAll(".filter-pills .pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document
        .querySelectorAll(".filter-pills .pill")
        .forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      activeAgent = btn.dataset.agent;
      renderTable();
    });
  });

  // Column sorting
  document.querySelectorAll("th.sortable").forEach((th) => {
    th.addEventListener("click", () => {
      const key = th.dataset.sort;
      if (sortKey === key) {
        sortAsc = !sortAsc;
      } else {
        sortKey = key;
        sortAsc = key === "avg_sec" || key === "tokens_output_m";
      }
      renderTable();
    });
  });

  // Copy buttons
  document.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const target = document.getElementById(btn.dataset.copyTarget);
      if (!target) return;
      try {
        await navigator.clipboard.writeText(target.textContent.trim());
        const prev = btn.textContent;
        btn.textContent = "Copied!";
        setTimeout(() => (btn.textContent = prev), 1600);
      } catch (_) {
        btn.textContent = "Copy failed";
      }
    });
  });

  // Lightbox for figures
  const lightbox = document.getElementById("lightbox");
  const lightboxImg = document.getElementById("lightbox-img");
  document.querySelectorAll(".fig-card img").forEach((img) => {
    img.addEventListener("click", () => {
      lightboxImg.src = img.src;
      lightboxImg.alt = img.alt;
      lightbox.classList.add("open");
      lightbox.setAttribute("aria-hidden", "false");
    });
  });
  lightbox.addEventListener("click", () => {
    lightbox.classList.remove("open");
    lightbox.setAttribute("aria-hidden", "true");
  });
})();
