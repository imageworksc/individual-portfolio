/* ImageWorks Creative — Individual portfolio pages
   The small behaviours every project page shares. Nothing here writes a
   style; it marks state with classes and lets the stylesheets decide what
   the marks mean. The exceptions are measurements, which depend on what has
   rendered: the headline's size when two lines will not fit (TITLE), and a
   live frame's width, height and scale (LIVE).

     ROOT      where the pages' files live, wherever a page is shown
     TITLE     the headline is held to two lines, whatever its length
     REVEAL    blocks come up as they enter the viewport
     LIGHTBOX  a shot opens full size in a <dialog>
     LIVE      a project's build running in its frame
     VIEW      desktop or mobile: the live frames at a phone's width
     BOOT

   Each part looks for what it needs and stands down if the page has none of
   it. An IIFE rather than a module, so the pages also open over file://. */
(() => {
  "use strict";

  /* ===== ROOT =====
     A page is also pasted into a Drupal field on another domain, where a
     relative path would point at that site. Paths are resolved against the
     address this script was loaded from (it lives in js/). */
  const ROOT = new URL("..", document.currentScript?.src || window.location.href).href;
  const scope = () => document.getElementById("ip-main") || document.body;

  /* ===== TITLE =====
     The stylesheet gives the headline a measure that breaks a long name into
     two lines. Where two will not fit, first the measure gives — the name may
     run to the content width — and only then the size, a pixel at a time,
     down to half. Lines are counted in layout pixels, which keeps the count
     right under the large-screen zoom. Runs again when the web font lands and
     when the window is resized. */
  const fitTitle = (el) => {
    const max = Number(el.dataset.lines) || 2;
    el.style.fontSize = "";
    el.style.maxWidth = "";
    const base = parseFloat(getComputedStyle(el).fontSize);
    const lines = () => Math.round(el.offsetHeight / parseFloat(getComputedStyle(el).lineHeight));
    if (lines() <= max) return;
    el.style.maxWidth = "var(--ip-wrap)";
    let size = base;
    while (lines() > max && size > base / 2) {
      size -= 1;
      el.style.fontSize = `${size}px`;
    }
  };

  const titles = () => {
    const els = [...document.querySelectorAll("[data-lines]")];
    if (!els.length) return;
    const fitAll = () => els.forEach(fitTitle);
    fitAll();
    document.fonts?.ready.then(fitAll);
    let timer = null;
    window.addEventListener("resize", () => {
      clearTimeout(timer);
      timer = setTimeout(fitAll, 120);
    }, { passive: true });
  };

  /* ===== REVEAL =====
     Anything marked .ip-rv is hidden by the stylesheet until it is marked
     is-in, once, the first time it comes into view. */
  const reveal = () => {
    const els = [...document.querySelectorAll(".ip-rv")];
    if (!els.length) return;
    if (!("IntersectionObserver" in window)) {
      els.forEach((el) => el.classList.add("is-in"));
      return;
    }
    const io = new IntersectionObserver((entries) => {
      for (const { isIntersecting, target } of entries) {
        if (!isIntersecting) continue;
        target.classList.add("is-in");
        io.unobserve(target);
      }
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.08 });
    els.forEach((el) => io.observe(el));
  };

  /* ===== LIGHTBOX =====
     One <dialog>, built once inside #ip-main (so the page's tokens reach it)
     and filled on each open from the shot that was clicked: its full-size
     image, its alt text, its caption. The document is marked ip-locked while
     it is open so the page behind does not scroll. Escape, the backdrop and
     the button all close it. */
  const lightbox = () => {
    const triggers = [...document.querySelectorAll("[data-zoom]")];
    if (!triggers.length) return;

    const dlg = document.createElement("dialog");
    dlg.className = "ip-lightbox";
    dlg.setAttribute("aria-label", "Enlarged image");
    dlg.innerHTML = `
      <div class="ip-lightbox__body">
        <div class="ip-lightbox__scroll"><img alt=""></div>
        <div class="ip-lightbox__cap"></div>
        <button type="button" class="ip-lightbox__close" aria-label="Close" autofocus>
          <svg class="ip-ic" aria-hidden="true"><use href="#ip-i-close"/></svg>
        </button>
      </div>`;
    scope().appendChild(dlg);

    const img = dlg.querySelector("img");
    const cap = dlg.querySelector(".ip-lightbox__cap");
    const scroll = dlg.querySelector(".ip-lightbox__scroll");
    const lock = (on) => document.documentElement.classList.toggle("ip-locked", on);

    const open = (src, alt, caption) => {
      img.src = src;
      img.alt = alt ?? "";
      cap.textContent = caption;
      scroll.scrollTop = 0;
      if (typeof dlg.showModal === "function") dlg.showModal(); else dlg.setAttribute("open", "");
      lock(true);
    };
    const close = () => {
      if (dlg.open) dlg.close(); else dlg.removeAttribute("open");
      lock(false);
    };

    for (const trigger of triggers) {
      trigger.addEventListener("click", () => {
        const inner = trigger.querySelector("img");
        const caption = trigger.closest("figure")?.querySelector("figcaption")?.textContent.trim() ?? "";
        open(new URL(trigger.dataset.zoom || inner?.src, ROOT).href, inner?.alt, caption);
      });
    }
    dlg.querySelector(".ip-lightbox__close").addEventListener("click", close);
    // a click on the backdrop lands on the dialog itself, not on its content
    dlg.addEventListener("click", ({ target }) => {
      if (target === dlg || target.classList.contains("ip-lightbox__body")) close();
    });
    dlg.addEventListener("close", () => lock(false));
  };

  /* ===== LIVE =====
     A project's build in a frame, laid out at the width it was designed for —
     a desktop's, a tablet's, or a phone's as the frame narrows — and scaled to
     fit. While on screen and asleep it drifts down the page by itself, so the
     build's scroll animations play; at the foot it rests, then starts again
     from the top. A click hands it the pointer; leaving the frame takes it
     back.

     The build is carried inside the page, minified, in
     <script type="text/plain" id="build-NAME"> (tools/embed_build.py puts it
     there), and handed to the frame as srcdoc as the frame nears the screen.
     A srcdoc document resolves its paths against the page that holds it, so
     a <base> pointing at ROOT goes in first: the build's images then load
     from this repository wherever the page is shown. Inside, the build is
     kept to itself: its #links scroll the frame rather than the page, links
     to other sites open in a new tab, and its other links and its form go
     nowhere. */
  const live = () => {
    const frames = [...document.querySelectorAll(".ip-live")];
    if (!frames.length) return;
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

    const readable = (iframe) => {
      try { return iframe.contentWindow.document.documentElement ? iframe.contentWindow : null; } catch { return null; }
    };

    const fit = (frame) => {
      const view = frame.querySelector(".ip-live__view");
      const iframe = view.querySelector("iframe");
      const w = view.clientWidth;
      if (!w) return;
      // the build at a phone's, a tablet's or a desktop's width — whichever
      // keeps its type closest to life size in a frame this wide
      const phone = w < 560;
      const tablet = !phone && w < 900;
      const pageW = phone ? 390 : tablet ? 768 : 1440;
      const pageH = phone ? 760 : tablet ? 1000 : 900;
      const scale = w / pageW;
      iframe.style.width = `${pageW}px`;
      iframe.style.height = `${pageH}px`;
      iframe.style.transform = `scale(${scale})`;
      view.style.height = `${Math.round(pageH * scale)}px`;
    };

    const contain = (iframe) => {
      const win = readable(iframe);
      if (!win || win.__ipContained) return;
      win.__ipContained = true;
      win.document.addEventListener("click", (e) => {
        const a = e.target.closest?.("a[href]");
        if (!a) return;
        const href = a.getAttribute("href");
        if (/^(tel|mailto):/.test(href)) return;
        e.preventDefault();
        if (/^https?:/.test(href)) { window.open(href, "_blank", "noopener"); return; }
        if (!href.startsWith("#")) return;
        const el = href.length > 1 && win.document.getElementById(href.slice(1));
        win.scrollTo({ top: el ? el.getBoundingClientRect().top + win.scrollY : 0, behavior: "smooth" });
      }, true);
      win.document.addEventListener("submit", (e) => e.preventDefault(), true);
    };

    const withBase = (html) => {
      const base = `<base href="${ROOT}">`;
      return /<head[^>]*>/i.test(html) ? html.replace(/<head[^>]*>/i, (m) => m + base) : base + html;
    };
    const load = (frame) => {
      const iframe = frame.querySelector("iframe");
      if (iframe.srcdoc) return;
      const source = document.getElementById(`build-${iframe.dataset.build}`);
      if (source) iframe.srcdoc = withBase(source.textContent.replace(/<\\\/script/gi, "</script"));
    };
    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver((entries) => {
        for (const { isIntersecting, target } of entries) {
          if (!isIntersecting) continue;
          io.unobserve(target);
          load(target);
        }
      }, { rootMargin: "800px 0px" });
      frames.forEach((f) => io.observe(f));
    } else {
      frames.forEach(load);
    }

    for (const frame of frames) {
      const iframe = frame.querySelector("iframe");
      iframe.addEventListener("load", () => contain(iframe));
      frame.querySelector(".ip-live__on")?.addEventListener("click", () => {
        frame.classList.add("is-live");
        iframe.tabIndex = 0;
        iframe.focus();
      });
      frame.addEventListener("mouseleave", () => {
        frame.classList.remove("is-live");
        iframe.tabIndex = -1;
      });
      fit(frame);
    }
    let timer = null;
    window.addEventListener("resize", () => {
      clearTimeout(timer);
      timer = setTimeout(() => frames.forEach(fit), 120);
    }, { passive: true });

    if (still || !("IntersectionObserver" in window)) return;
    for (const frame of frames) {
      const iframe = frame.querySelector("iframe");
      let onScreen = false;
      let restUntil = 0;
      new IntersectionObserver(([entry]) => { onScreen = entry.isIntersecting; }, { threshold: 0.2 }).observe(frame);
      const tick = (now) => {
        requestAnimationFrame(tick);
        if (!onScreen || frame.classList.contains("is-live") || now < restUntil) return;
        const win = readable(iframe);
        if (!win) return;
        const end = win.document.documentElement.scrollHeight - win.innerHeight;
        if (end <= 0) return;
        if (win.scrollY >= end - 1) {
          restUntil = now + 2500;
          setTimeout(() => win.scrollTo({ top: 0, behavior: "instant" }), 1800);
          return;
        }
        // instant: the build may ask for smooth scrolling, which would
        // restart a glide on every frame and barely move
        win.scrollBy({ top: 1.6, behavior: "instant" });
      };
      requestAnimationFrame(tick);
    }
  };

  /* ===== VIEW =====
     Desktop or mobile: two chips over the stage. Mobile holds the stage to a
     phone's width; the frames then lay the build out at a phone's width on
     their next fit, which a resize asks for. Each build is reloaded at its
     new width once the frame has it, since a site sets some things up only
     when it loads — a menu that hides off-screen on a phone would otherwise
     slide away in view, a carousel keep its desktop measure. */
  const views = () => {
    const chips = [...document.querySelectorAll("[data-view]")];
    if (!chips.length) return;
    const stages = [...document.querySelectorAll(".ip-stage")];
    for (const chip of chips) {
      chip.addEventListener("click", () => {
        const mobile = chip.dataset.view === "mobile";
        for (const c of chips) {
          const on = c === chip;
          c.classList.toggle("ip-chip--on", on);
          c.setAttribute("aria-pressed", String(on));
        }
        const changed = stages.filter((s) => s.classList.contains("is-mobile") !== mobile);
        changed.forEach((s) => s.classList.toggle("is-mobile", mobile));
        window.dispatchEvent(new Event("resize"));
        // LIVE fits 120ms after a resize; reload once it has
        setTimeout(() => {
          for (const iframe of changed.flatMap((s) => [...s.querySelectorAll("iframe")])) {
            if (!iframe.srcdoc) continue;
            try { iframe.contentWindow.location.reload(); } catch { /* not ours to reload */ }
          }
        }, 200);
      });
    }
  };

  /* ===== BOOT ===== */
  const boot = () => {
    titles();
    reveal();
    lightbox();
    live();
    views();
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
