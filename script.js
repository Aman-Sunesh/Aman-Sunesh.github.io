(() => {
    const root = document.documentElement;
    root.classList.add("js");
    const themeToggle = document.getElementById("theme-toggle");
    const themeColor = document.querySelector('meta[name="theme-color"]');
    function applyTheme(theme) {
        root.dataset.theme = theme;
        themeToggle.textContent = theme === "dark" ? "Light mode" : "Dark mode";
        themeColor.content = getComputedStyle(root).getPropertyValue("--paper").trim();
    }
    applyTheme(root.dataset.theme);
    themeToggle.addEventListener("click", () => {
        const theme = root.dataset.theme === "dark" ? "light" : "dark";
        applyTheme(theme);
        try { localStorage.setItem("aman-portfolio-theme", theme); } catch { /* The theme still applies on this page. */ }
    });

    const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
    const clips = [...document.querySelectorAll("video[data-src]")];
    const toggle = document.getElementById("motion");
    const viewer = document.getElementById("viewer");
    const viewerMedia = document.getElementById("viewer-media");
    const fullFigure = document.getElementById("viewer-full-figure");
    const onscreen = new Set();
    let playPreference;
    let opener;

    function startPlayback(video) {
        if (!video.paused || video.error) return;
        video.play().catch(error => {
            if (error.name === "AbortError") {
                console.debug("Portfolio video playback interrupted", video.currentSrc, error.message);
                return;
            }
            video.classList.remove("is-playing");
            console.warn("Portfolio video could not play", video.currentSrc, error.name, error.message);
        });
    }

    function syncPlayback(video) {
        const play = (playPreference ?? !reducedMotion.matches) &&
            onscreen.has(video) && !video.closest("[hidden]") &&
            !document.hidden && !viewer.open;
        if (!play) {
            video.pause();
            return;
        }
        if (!video.getAttribute("src")) video.src = video.dataset.src;
        video.muted = true;
        startPlayback(video);
    }

    function refreshPlayback() {
        if (toggle) toggle.textContent = (playPreference ?? !reducedMotion.matches) ? "Pause previews" : "Play previews";
        clips.forEach(syncPlayback);
    }

    if ("IntersectionObserver" in window) {
        const frames = new Map(clips.map(clip => [clip.closest(".media-frame"), clip]));
        const observer = new IntersectionObserver(events => {
            for (const event of events) {
                const clip = frames.get(event.target);
                if (event.isIntersecting) onscreen.add(clip);
                else onscreen.delete(clip);
                syncPlayback(clip);
            }
        });
        for (const [frame, clip] of frames) {
            clip.addEventListener("playing", () => clip.classList.add("is-playing"));
            clip.addEventListener("pause", () => clip.classList.remove("is-playing"));
            clip.addEventListener("error", () => {
                clip.classList.remove("is-playing");
                console.warn("Portfolio video failed to load", clip.currentSrc, clip.error?.message);
            });
            observer.observe(frame);
        }
    }

    toggle?.addEventListener("click", () => {
        playPreference = !(playPreference ?? !reducedMotion.matches);
        refreshPlayback();
    });
    reducedMotion.addEventListener("change", () => {
        playPreference = undefined;
        refreshPlayback();
    });
    document.addEventListener("visibilitychange", refreshPlayback);

    document.addEventListener("click", event => {
        const anchor = event.target.closest("[data-preview]");
        if (!anchor || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || !viewer.showModal) return;
        event.preventDefault();
        opener = anchor;
        document.getElementById("viewer-title").textContent = anchor.dataset.title;
        document.getElementById("viewer-caption").textContent = anchor.dataset.caption;
        const isFigure = anchor.dataset.kind === "figure";
        const media = document.createElement(isFigure ? "img" : "video");
        media.src = anchor.dataset.preview;
        fullFigure.hidden = !isFigure;
        if (isFigure) fullFigure.href = media.src;
        if (media instanceof HTMLVideoElement) {
            media.controls = true;
            media.muted = true;
            media.loop = true;
            media.playsInline = true;
            media.poster = anchor.querySelector("img").src;
            media.setAttribute("aria-label", anchor.dataset.title);
        } else media.alt = anchor.dataset.caption;
        viewerMedia.replaceChildren(media);
        viewer.showModal();
        refreshPlayback();
        if (media instanceof HTMLVideoElement && !reducedMotion.matches) startPlayback(media);
    });

    function closeViewer() {
        if (viewer.open) viewer.close();
        viewerMedia.replaceChildren();
        opener?.focus({ preventScroll: true });
        opener = undefined;
        refreshPlayback();
    }
    document.getElementById("viewer-close").addEventListener("click", closeViewer);
    viewer.addEventListener("cancel", event => {
        event.preventDefault();
        closeViewer();
    });

    const filters = document.getElementById("filters");
    if (filters) {
        const type = document.getElementById("work-type");
        const areaButtons = [...filters.querySelectorAll("[data-area]")];
        const entries = [...document.querySelectorAll(".research-entry")];
        const groups = [...document.querySelectorAll(".research-group")];
        const params = new URLSearchParams(location.search);
        const requestedType = params.get("type") ??
            ({ "#publications": "publication", "#ongoing-research": "ongoing", "#projects": "engineering" })[location.hash];
        let area = areaButtons.some(button => button.dataset.area === params.get("area")) ? params.get("area") : "all";
        if ([...type.options].some(option => option.value === requestedType)) type.value = requestedType;
        function filter() {
            let visible = 0;
            for (const entry of entries) {
                entry.hidden = !((type.value === "all" || type.value === entry.dataset.type) &&
                    (area === "all" || entry.dataset.areas.split(" ").includes(area)));
                if (!entry.hidden) visible++;
            }
            for (const group of groups) group.hidden = !group.querySelector(".research-entry:not([hidden])");
            for (const button of areaButtons) button.setAttribute("aria-pressed", String(button.dataset.area === area));
            document.getElementById("results").textContent = visible + (visible === 1 ? " entry" : " entries");
            document.getElementById("empty").hidden = visible !== 0;
            refreshPlayback();
        }
        for (const button of areaButtons) {
            button.addEventListener("click", () => {
                area = button.dataset.area;
                filter();
            });
        }
        type.addEventListener("change", filter);
        filter();
    }
    refreshPlayback();
})();
