/* Motion Pack 12 — shell interactions + live Lottie showcase + playground. */
(function () {
  'use strict';
  window.__mpReady = true;

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var doc = document.documentElement;
  var reduceMotion = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var hoverFine = !!(window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches);

  /* ---------------------------------------------------------- shell */
  var header = $('#siteHeader');
  var progress = $('#scrollProgress');
  var navLinks = $$('.nav-link[href^="#"]');
  var navSections = navLinks.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); }).filter(Boolean);
  var tocLinks = $$('.research-toc [data-toc]');
  var tocSections = tocLinks.map(function (a) { return document.getElementById(a.getAttribute('data-toc')); }).filter(Boolean);

  function updateActiveNav(y) {
    if (!navSections.length) return;
    var cur = '';
    navSections.forEach(function (s) {
      if (s.getBoundingClientRect().top + y <= y + 140) cur = '#' + s.id;
    });
    navLinks.forEach(function (a) {
      var on = cur && a.getAttribute('href') === cur;
      a.classList.toggle('is-active', !!on);
      if (on) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
    });
  }

  function updateToc(y) {
    if (!tocSections.length) return;
    var cur = tocSections[0].id;
    tocSections.forEach(function (s) {
      if (s.getBoundingClientRect().top + y <= y + 150) cur = s.id;
    });
    tocLinks.forEach(function (a) {
      var on = a.getAttribute('data-toc') === cur;
      a.classList.toggle('is-active', on);
      if (on) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
    });
  }

  var scrollTicking = false;
  function onScroll() {
    var y = window.scrollY || window.pageYOffset || 0;
    if (header) header.classList.toggle('is-scrolled', y > 8);
    if (progress) {
      var h = document.documentElement.scrollHeight - window.innerHeight;
      var p = h > 0 ? Math.min(1, Math.max(0, y / h)) : 0;
      progress.style.transform = 'scaleX(' + p.toFixed(4) + ')';
    }
    updateActiveNav(y);
    updateToc(y);
    scrollTicking = false;
  }
  function requestScroll() {
    if (scrollTicking) return;
    scrollTicking = true;
    window.requestAnimationFrame(onScroll);
  }
  window.addEventListener('scroll', requestScroll, { passive: true });
  window.addEventListener('resize', requestScroll);
  onScroll();

  // mobile menu
  var menuBtn = $('#menuBtn');
  var mobileMenu = $('#mobileMenu');
  var menuOpen = false;
  function setMenu(open) {
    if (!menuBtn || !mobileMenu) return;
    menuOpen = open;
    mobileMenu.hidden = !open;
    document.body.classList.toggle('menu-open', open);
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.setAttribute('aria-label', open ? '关闭菜单' : '打开菜单');
    var use = menuBtn.querySelector('use');
    if (use) use.setAttribute('href', open ? '#i-close' : '#i-menu');
    if (open) {
      var first = mobileMenu.querySelector('a');
      if (first) first.focus({ preventScroll: true });
    } else {
      menuBtn.focus({ preventScroll: true });
    }
  }
  if (menuBtn && mobileMenu) {
    menuBtn.addEventListener('click', function () { setMenu(!menuOpen); });
    $$('a', mobileMenu).forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
    window.addEventListener('resize', function () { if (menuOpen && window.innerWidth > 1080) setMenu(false); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menuOpen) { setMenu(false); }
    });
  }

  // reveal on scroll
  var revealEls = $$('[data-reveal]');
  if (reduceMotion || !('IntersectionObserver' in window)) {
    revealEls.forEach(function (el) { el.classList.add('is-visible'); });
  } else {
    var revealIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          revealIO.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    revealEls.forEach(function (el) { revealIO.observe(el); });
  }

  // pointer glow for cards
  if (!reduceMotion && hoverFine) {
    $$('[data-glow], .motion-card').forEach(function (el) {
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect();
        el.style.setProperty('--mx', (e.clientX - r.left).toFixed(1) + 'px');
        el.style.setProperty('--my', (e.clientY - r.top).toFixed(1) + 'px');
      });
    });
  }

  /* ---------------------------------------------------------- lottie helpers */
  var hasLottie = !!(window.lottie && window.PACK && window.MP12);
  var STAGE_THEME = {
    primary: '#6E8BFF', accent: '#FF5FA2', ok: '#3DDC97', danger: '#FF6B6B',
    ink: '#E8ECF3', neutral: '#3A4252', paper: '#111218'
  };
  var THEME_UI = [
    { key: '联邦蓝（默认）', short: '联邦蓝', dots: ['#2F5BEA', '#FF4F9A', '#1FA971'] },
    { key: '荧光粉', short: '荧光粉', dots: ['#E8318A', '#2F5BEA', '#1FA971'] },
    { key: '墨色单色', short: '墨色单色', dots: ['#1E2430', '#6E6E73', '#D5D2CA'] },
    { key: '座舱夜间', short: '座舱夜间', dots: ['#6FA8FF', '#FFB547', '#45C08A'] }
  ];
  function themeMeta(key) {
    for (var i = 0; i < THEME_UI.length; i++) if (THEME_UI[i].key === key) return THEME_UI[i];
    return THEME_UI[0];
  }
  function themeLook(key) {
    var t = (window.MP12 && MP12.THEMES[key]) || {};
    var dark = !!t.paper;
    return { bg: t.paper || '#FFFFFF', fg: dark ? (t.ink || '#E8ECF3') : '#1E2430', dark: dark, map: t };
  }
  function markerName(m) { return (m && m.payload && m.payload.name) || (m && m.name) || ''; }
  function findMarker(anim, name) {
    var ms = (anim && anim.markers) || [];
    for (var i = 0; i < ms.length; i++) if (markerName(ms[i]) === name) return ms[i];
    return null;
  }
  function playSeg(anim, name) {
    var m = findMarker(anim, name);
    if (!m) return false;
    anim.loop = false;
    anim.playSegments([m.time, m.time + m.duration], true);
    return true;
  }
  function endFrameOf(anim, name, fallback) {
    var m = findMarker(anim, name);
    var max = Math.max(0, Math.floor(anim.totalFrames || fallback || 1) - 1);
    return m ? Math.min(max, Math.round(m.time + m.duration - 1)) : Math.min(max, fallback || 0);
  }
  function dotsHtml(dots) {
    return '<span class="tp-dots" aria-hidden="true">' + dots.map(function (c) { return '<i style="background:' + c + '"></i>'; }).join('') + '</span>';
  }

  /* ---------------------------------------------------------- hero */
  if (hasLottie) {
    var heroHeart = null, heroHeartReady = false, heroCount = 0;
    var heroHeartEl = $('#heroLottie');
    if (heroHeartEl) {
      heroHeart = lottie.loadAnimation({
        container: heroHeartEl, renderer: 'svg', loop: false, autoplay: false,
        animationData: MP12.recolor(PACK.files['like-heart'], STAGE_THEME)
      });
      heroHeart.addEventListener('DOMLoaded', function () {
        heroHeartReady = true;
        if (reduceMotion) {
          heroHeart.goToAndStop(Math.max(0, heroHeart.totalFrames - 1), true);
        } else {
          heroHeart.goToAndStop(0, true);
          setTimeout(function () {
            if (heroHeartReady && heroCount === 0) playHeroHeart(false);
          }, 650);
        }
      });
    }
    function playHeroHeart(countIt) {
      if (!heroHeart || !heroHeartReady) return;
      if (countIt !== false) {
        heroCount += 1;
        var c = $('#heroCount');
        if (c) c.textContent = 'tap × ' + heroCount;
      }
      if (reduceMotion) {
        heroHeart.goToAndStop(Math.max(0, heroHeart.totalFrames - 1), true);
        return;
      }
      playSeg(heroHeart, 'tap');
    }
    var heroHeartBtn = $('#heroHeart');
    if (heroHeartBtn) heroHeartBtn.addEventListener('click', function (e) { e.stopPropagation(); playHeroHeart(); });
    var heroStage = $('#heroStage');
    if (heroStage) heroStage.addEventListener('click', function (e) {
      if (e.target.closest && e.target.closest('#heroHeart')) return;
      playHeroHeart();
    });

    var heroToggle = null, heroToggleReady = false, heroToggleOn = false;
    var heroToggleEl = $('#heroToggleLottie');
    if (heroToggleEl) {
      heroToggle = lottie.loadAnimation({
        container: heroToggleEl, renderer: 'svg', loop: false, autoplay: false,
        animationData: MP12.recolor(PACK.files['toggle-switch'], STAGE_THEME)
      });
      heroToggle.addEventListener('DOMLoaded', function () {
        heroToggleReady = true;
        heroToggle.goToAndStop(0, true);
      });
    }
    var heroToggleBtn = $('#heroToggle');
    if (heroToggleBtn) heroToggleBtn.addEventListener('click', function () {
      if (!heroToggle || !heroToggleReady) return;
      heroToggleOn = !heroToggleOn;
      heroToggleBtn.setAttribute('aria-checked', String(heroToggleOn));
      var s = $('#heroToggleState');
      if (s) s.textContent = heroToggleOn ? 'true' : 'false';
      var mk = heroToggleOn ? 'to-on' : 'to-off';
      if (reduceMotion) {
        heroToggle.goToAndStop(endFrameOf(heroToggle, mk, 12), true);
      } else {
        playSeg(heroToggle, mk);
      }
    });
  }

  /* ---------------------------------------------------------- mosaic */
  var ACTIVE_SEG = { 'toggle-switch': 'to-on', 'icon-menu-close': 'to-close', 'icon-play-pause': 'to-pause' };
  function activeFrame(anim, segName) {
    var m = findMarker(anim, segName);
    var max = Math.max(0, Math.floor(anim.totalFrames || 1) - 1);
    if (!m) return max;
    return Math.min(max, Math.round(m.time + m.duration));
  }
  if (hasLottie) {
    var mosaicAnims = [];
    var mosaicItems = {};
    $$('.mc-lottie[data-lottie]').forEach(function (el) {
      var id = el.getAttribute('data-lottie');
      var it = PACK.manifest.items.filter(function (x) { return x.id === id; })[0];
      if (!it) return;
      mosaicItems[id] = it;
      var isCharge = id === 'hmi-charge-level';
      var activeSeg = ACTIVE_SEG[id];
      var a = lottie.loadAnimation({
        container: el, renderer: 'svg', loop: !!it.loop && !activeSeg, autoplay: false,
        animationData: MP12.recolor(PACK.files[id], STAGE_THEME)
      });
      var rec = { el: el, id: id, it: it, a: a, played: false, visible: false, card: el.closest('.motion-card'), activeSeg: activeSeg };
      mosaicAnims.push(rec);
      a.addEventListener('DOMLoaded', function () {
        if (activeSeg) {
          a.loop = false;
          if (reduceMotion) { a.goToAndStop(activeFrame(a, activeSeg), true); return; }
          if (rec.visible && !rec.played) {
            rec.played = true;
            a.playSegments([0, activeFrame(a, activeSeg)], true);
          } else {
            a.goToAndStop(activeFrame(a, activeSeg), true);
          }
          return;
        }
        if (reduceMotion) {
          if (isCharge) a.goToAndStop(60, true);
          else if (it.loop) a.goToAndStop(0, true);
          else a.goToAndStop(Math.max(0, a.totalFrames - 1), true);
        } else if (isCharge) {
          a.goToAndStop(60, true);
        } else if (!it.loop && rec.visible && !rec.played) {
          rec.played = true;
          a.goToAndPlay(0, true);
        }
      });
    });
    var mosaicByEl = {};
    mosaicAnims.forEach(function (rec) { if (rec.card) mosaicByEl[rec.card.getAttribute('data-anim')] = rec; });

    if ('IntersectionObserver' in window) {
      var mosaicIO = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          var card = entry.target;
          var rec = mosaicByEl[card.getAttribute('data-anim')];
          if (!rec) return;
          rec.visible = entry.isIntersecting;
          if (rec.id === 'hmi-charge-level') return;
          if (entry.isIntersecting) {
            if (reduceMotion) return;
            if (rec.activeSeg) {
              if (!rec.played) {
                rec.played = true;
                rec.a.playSegments([0, activeFrame(rec.a, rec.activeSeg)], true);
              }
            } else if (rec.it.loop) {
              rec.a.play();
            } else if (!rec.played) {
              rec.played = true;
              rec.a.goToAndPlay(0, true);
            }
          } else if (rec.it.loop) {
            rec.a.pause();
          }
        });
      }, { threshold: 0.25 });
      mosaicAnims.forEach(function (rec) { if (rec.card) mosaicIO.observe(rec.card); });
    } else {
      mosaicAnims.forEach(function (rec) {
        if (reduceMotion) return;
        if (rec.activeSeg) rec.a.goToAndStop(activeFrame(rec.a, rec.activeSeg), true);
        else if (rec.it.loop) rec.a.play();
      });
    }

    // replay one-shot tiles on hover / focus
    if (!reduceMotion) {
      mosaicAnims.forEach(function (rec) {
        if (!rec.card || (rec.it.loop && !rec.activeSeg) || rec.id === 'hmi-charge-level') return;
        var replay = function () {
          if (!rec.a) return;
          if (rec.activeSeg) {
            rec.a.loop = false;
            rec.a.playSegments([0, activeFrame(rec.a, rec.activeSeg)], true);
          } else {
            rec.a.goToAndPlay(0, true);
          }
        };
        rec.card.addEventListener('pointerenter', replay);
        rec.card.addEventListener('focusin', replay);
      });
    }

    // charge slider inside mosaic card
    var mcRange = $('#mcCharge');
    if (mcRange) {
      var mcOut = $('#mcChargeO');
      var chargeRec = mosaicByEl['hmi-charge-level'];
      mcRange.addEventListener('input', function () {
        var v = Number(mcRange.value);
        if (mcOut) mcOut.textContent = String(v);
        if (chargeRec && chargeRec.a) chargeRec.a.goToAndStop(v, true);
      });
    }
  }

  /* ---------------------------------------------------------- design demos */
  if (hasLottie) {
    // theme demo
    var themeDemo = $('#themeDemo');
    var themeLottieEl = $('#themeLottie');
    var themeNow = $('#themeNow');
    var themeAnim = null;
    function showThemeDemo(key) {
      if (!themeLottieEl) return;
      var look = themeLook(key);
      var meta = themeMeta(key);
      if (themeDemo) {
        themeDemo.style.setProperty('--demo-bg', look.bg);
        themeDemo.style.setProperty('--demo-fg', look.fg);
        themeDemo.classList.toggle('is-dark', look.dark);
      }
      if (themeNow) themeNow.textContent = meta.short;
      $$('.swatch[data-demo-theme]').forEach(function (b) {
        b.setAttribute('aria-pressed', String(b.getAttribute('data-demo-theme') === key));
      });
      if (themeAnim) { themeAnim.destroy(); themeAnim = null; }
      themeLottieEl.innerHTML = '';
      themeAnim = lottie.loadAnimation({
        container: themeLottieEl, renderer: 'svg', loop: false, autoplay: !reduceMotion,
        animationData: MP12.recolor(PACK.files['like-heart'], look.map)
      });
      themeAnim.addEventListener('DOMLoaded', function () {
        if (reduceMotion) themeAnim.goToAndStop(Math.max(0, themeAnim.totalFrames - 1), true);
      });
    }
    $$('.swatch[data-demo-theme]').forEach(function (b) {
      b.addEventListener('click', function () { showThemeDemo(b.getAttribute('data-demo-theme')); });
    });
    if (themeLottieEl) showThemeDemo(THEME_UI[0].key);

    // HMI demo
    var hmiLottieEl = $('#hmiLottie');
    var hmiState = $('#hmiState');
    var hmiReplay = $('#hmiReplay');
    var hmiAnim = null, hmiMode = 'drive', hmiReady = false;
    function applyHmi(mode, forceReplay) {
      if (!hmiAnim || !hmiReady) return;
      hmiMode = mode;
      $$('.seg-btn[data-hmi]').forEach(function (b) {
        var on = b.getAttribute('data-hmi') === mode;
        b.classList.toggle('is-active', on);
        b.setAttribute('aria-pressed', String(on));
      });
      if (mode === 'drive') {
        hmiAnim.loop = false;
        hmiAnim.goToAndStop(0, true);
        if (hmiState) hmiState.textContent = '第 0 帧 · 静态';
        if (hmiReplay) hmiReplay.disabled = true;
      } else {
        if (hmiReplay) hmiReplay.disabled = false;
        if (reduceMotion) {
          hmiAnim.goToAndStop(Math.max(0, hmiAnim.totalFrames - 1), true);
          if (hmiState) hmiState.textContent = 'Reduce Motion · 静态结果';
        } else {
          if (hmiState) hmiState.textContent = '脉冲 2 次后停住';
          if (forceReplay !== false || hmiAnim.isPaused) {
            hmiAnim.loop = false;
            hmiAnim.goToAndPlay(0, true);
          }
        }
      }
    }
    if (hmiLottieEl) {
      hmiAnim = lottie.loadAnimation({
        container: hmiLottieEl, renderer: 'svg', loop: false, autoplay: false,
        animationData: MP12.recolor(PACK.files['hmi-attention'], STAGE_THEME)
      });
      hmiAnim.addEventListener('DOMLoaded', function () {
        hmiReady = true;
        applyHmi('drive');
      });
      $$('.seg-btn[data-hmi]').forEach(function (b) {
        b.addEventListener('click', function () { applyHmi(b.getAttribute('data-hmi'), true); });
      });
      if (hmiReplay) {
        hmiReplay.disabled = true;
        hmiReplay.addEventListener('click', function () {
          if (hmiMode !== 'park') return;
          applyHmi('park', true);
        });
      }
    }
  }

  /* ---------------------------------------------------------- playground */
  var MP = {};
  (function initPlayground() {
    var root = $('#playground');
    if (!root || !hasLottie) return;
    var items = PACK.manifest.items;
    var byId = {};
    items.forEach(function (it) { byId[it.id] = it; });

    var pickerGrid = $('#pickerGrid');
    var pgFilters = $('#pgFilters');
    var pickerCount = $('#pickerCount');
    var stageViewport = $('#stageViewport');
    var stage = $('#stage');
    var stagePlay = $('#stagePlay');
    var stageHint = $('#stageHint');
    var stageCat = $('#stageCat');
    var stageFileName = $('#stageFileName');
    var stageMeta = $('#stageMeta');
    var pgThemes = $('#pgThemes');
    var loopEl = $('#loop');
    var spd = $('#spd');
    var spdO = $('#spdO');
    var scrub = $('#scrub');
    var frO = $('#frO');
    var inputsBox = $('#inputs');
    var hmiNote = $('#hmiNote');
    var dl = $('#dl');
    var sizeNote = $('#sizeNote');
    var snippetEl = $('#snippet');
    var copyBtn = $('#copy');
    var codeTabs = $$('.code-tab[data-code]');

    var state = {
      id: 'like-heart',
      themeKey: THEME_UI[0].key,
      speed: 1,
      loop: false,
      codeTab: 'web',
      cat: '全部',
      inputValues: {}
    };
    var anim = null;
    var current = null;
    var pickAnims = [];
    var copyTimer = null;

    function curItem() { return byId[state.id]; }
    function bytesOf(str) { return new TextEncoder().encode(str).length; }

    // category filters
    var cats = ['全部'];
    items.forEach(function (it) { if (cats.indexOf(it.cat) === -1) cats.push(it.cat); });
    cats.forEach(function (cat) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'chip'; b.textContent = cat;
      b.setAttribute('data-cat', cat);
      b.setAttribute('aria-pressed', String(cat === '全部'));
      b.addEventListener('click', function () { setCat(cat); });
      pgFilters.appendChild(b);
    });

    // picker tiles
    items.forEach(function (it) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'pick';
      b.setAttribute('data-id', it.id);
      b.setAttribute('aria-pressed', 'false');
      b.setAttribute('aria-label', it.name + '，' + it.cat + '，' + it.ms + ' 毫秒');
      var pv = document.createElement('span'); pv.className = 'pick-pv'; pv.setAttribute('aria-hidden', 'true');
      var holder = document.createElement('span'); pv.appendChild(holder);
      var nm = document.createElement('span'); nm.className = 'pick-name'; nm.textContent = it.name;
      var mt = document.createElement('span'); mt.className = 'pick-meta'; mt.textContent = it.cat + ' · ' + it.ms + 'ms';
      b.appendChild(pv); b.appendChild(nm); b.appendChild(mt);
      b.addEventListener('click', function () { openItem(it.id, true); });
      pickerGrid.appendChild(b);
      var pickSeg = ACTIVE_SEG[it.id];
      var a = lottie.loadAnimation({
        container: holder, renderer: 'svg', loop: !!it.loop && !pickSeg, autoplay: !reduceMotion && !pickSeg,
        animationData: MP12.recolor(PACK.files[it.id], STAGE_THEME)
      });
      a.addEventListener('DOMLoaded', function () {
        if (pickSeg) {
          a.loop = false;
          a.goToAndStop(activeFrame(a, pickSeg), true);
          return;
        }
        if (reduceMotion) {
          if (it.id === 'hmi-charge-level') a.goToAndStop(60, true);
          else if (it.loop) a.goToAndStop(0, true);
          else a.goToAndStop(Math.max(0, a.totalFrames - 1), true);
        }
      });
      pickAnims.push({ el: b, id: it.id, cat: it.cat, a: a });
    });

    function setCat(cat) {
      state.cat = cat;
      $$('.chip', pgFilters).forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-cat') === cat)); });
      var visible = 0, firstVisible = null;
      pickAnims.forEach(function (p) {
        var show = cat === '全部' || p.cat === cat;
        p.el.hidden = !show;
        if (show) { visible += 1; if (!firstVisible) firstVisible = p.id; }
      });
      pickerCount.textContent = String(visible);
      var curVisible = pickAnims.some(function (p) { return p.id === state.id && !p.el.hidden; });
      if (!curVisible && firstVisible) openItem(firstVisible, false);
    }

    // theme pills
    THEME_UI.forEach(function (t) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'theme-pill';
      b.setAttribute('data-theme-key', t.key);
      b.setAttribute('aria-pressed', String(t.key === state.themeKey));
      b.innerHTML = dotsHtml(t.dots) + '<span>' + t.short + '</span>';
      b.addEventListener('click', function () { setTheme(t.key); });
      pgThemes.appendChild(b);
    });

    function updatePickerPressed() {
      pickAnims.forEach(function (p) { p.el.setAttribute('aria-pressed', String(p.id === state.id)); });
    }

    function updateStageChrome() {
      var it = current, look = themeLook(state.themeKey);
      stageViewport.style.setProperty('--stage-bg', look.bg);
      stageViewport.style.setProperty('--stage-fg', look.fg);
      stageViewport.classList.toggle('is-dark', look.dark);
      stageCat.textContent = it.cat;
      stageFileName.textContent = it.file;
      stageMeta.textContent = it.frames + ' 帧 · ' + it.ms + ' ms · ' + it.fr + ' fps';
      hmiNote.textContent = '用法：' + it.hmi;
      var themed = JSON.stringify(MP12.recolor(PACK.files[it.id], look.map));
      sizeNote.textContent = bytesOf(themed).toLocaleString() + ' 字节 · gzip ' + it.gzip.toLocaleString();
      var hasTrigger = it.inputs.some(function (x) { return x[0] === 'trigger'; });
      if (hasTrigger) {
        var trig = it.inputs.filter(function (x) { return x[0] === 'trigger'; })[0];
        stageHint.textContent = '点按触发 ' + trig[2];
        stageHint.classList.remove('is-hidden');
        stagePlay.setAttribute('aria-label', '触发 ' + trig[1] + ' 输入');
      } else if (it.inputs.length) {
        stageHint.classList.add('is-hidden');
        stagePlay.setAttribute('aria-label', it.name + ' 动效舞台');
      } else {
        stageHint.textContent = state.loop ? '循环播放中' : '点按重播';
        stageHint.classList.remove('is-hidden');
        stagePlay.setAttribute('aria-label', '重播 ' + it.name);
      }
    }

    function defaultInputs(it) {
      var vals = {};
      it.inputs.forEach(function (x) {
        if (x[0] === 'number') vals[x[1]] = 60;
        else if (x[0] === 'boolean') vals[x[1]] = false;
      });
      return vals;
    }

    function setFrameUI(f) {
      f = Math.max(0, Math.min(current.frames - 1, Math.round(f)));
      scrub.value = String(f);
      frO.textContent = f + ' / ' + current.frames;
    }

    // playSegments() narrows lottie's internal range (firstFrame/totalFrames);
    // restore the full timeline before scrubbing or using goToAndStop with absolute frames.
    function resetFull() {
      if (!anim || !current) return;
      anim.loop = false;
      anim.segments.length = 0;
      anim.resetSegments(true);
      anim.pause();
    }

    function postLoaded() {
      if (!anim || !current) return;
      var it = current;
      if (it.id === 'hmi-charge-level') {
        var v = Number(state.inputValues.level == null ? 60 : state.inputValues.level);
        resetFull();
        anim.goToAndStop(v, true);
        setFrameUI(v);
        return;
      }
      if (!it.inputs.length) {
        anim.loop = !!state.loop;
        if (reduceMotion) {
          anim.goToAndStop(0, true);
          setFrameUI(0);
        } else if (state.loop) {
          anim.play();
        } else {
          anim.goToAndPlay(0, true);
        }
        return;
      }
      var first = it.inputs[0];
      if (first[0] === 'trigger') {
        if (reduceMotion) {
          anim.goToAndStop(Math.max(0, anim.totalFrames - 1), true);
          setFrameUI(Math.max(0, anim.totalFrames - 1));
        } else {
          anim.loop = false;
          var m = findMarker(anim, first[2]);
          if (m) anim.playSegments([m.time, m.time + m.duration], true);
        }
      } else if (first[0] === 'boolean') {
        state.inputValues[first[1]] = false;
        syncBoolUI(first[1], false);
        if (first[1] === 'isListening') {
          anim.goToAndStop(Math.max(0, anim.totalFrames - 1), true);
          setFrameUI(Math.max(0, anim.totalFrames - 1));
        } else {
          anim.goToAndStop(0, true);
          setFrameUI(0);
        }
      } else if (first[0] === 'number') {
        var val = 60;
        state.inputValues[first[1]] = val;
        syncNumberUI(first[1], val);
        anim.goToAndStop(val, true);
        setFrameUI(val);
      }
    }

    function loadCurrent() {
      if (anim) { anim.destroy(); anim = null; }
      stage.innerHTML = '';
      current = curItem();
      state.inputValues = defaultInputs(current);
      updateStageChrome();
      updatePickerPressed();
      var look = themeLook(state.themeKey);
      anim = lottie.loadAnimation({
        container: stage, renderer: 'svg', loop: false, autoplay: false,
        animationData: MP12.recolor(PACK.files[current.id], look.map)
      });
      anim.setSpeed(state.speed);
      scrub.max = String(Math.max(0, current.frames - 1));
      setFrameUI(0);
      anim.addEventListener('DOMLoaded', postLoaded);
      anim.addEventListener('enterFrame', function () {
        if (!anim || !current) return;
        var f = Math.round(anim.currentFrame + (anim.firstFrame || 0));
        setFrameUI(f);
      });
      renderInputs();
      cleanupCodeTabAndSnippet();
      // if DOMLoaded fires before listener due to cache/sync, apply defensively
      if (anim.isLoaded) postLoaded();
    }

    function syncBoolUI(name, v) {
      var b = inputsBox.querySelector('[data-input="' + name + '"]');
      if (!b) return;
      b.setAttribute('aria-pressed', String(v));
      var lbl = b.querySelector('.bool-label');
      if (lbl) lbl.textContent = name + ' = ' + (v ? 'true' : 'false');
    }
    function syncNumberUI(name, v) {
      var w = inputsBox.querySelector('[data-num="' + name + '"]');
      if (!w) return;
      var r = w.querySelector('input');
      var o = w.querySelector('output');
      if (r) r.value = String(v);
      if (o) o.textContent = String(v);
    }

    function applyBoolean(name, v) {
      if (!anim || !current) return;
      anim.loop = false;
      if (name === 'isListening') {
        if (v) {
          playSeg(anim, 'listening');
          if (reduceMotion) {
            anim.loop = false;
            anim.goToAndStop(0, true);
          } else {
            anim.loop = true;
          }
        } else {
          if (reduceMotion) anim.goToAndStop(endFrameOf(anim, 'settle', current.frames - 1), true);
          else playSeg(anim, 'settle');
        }
        return;
      }
      var mks = current.markers || [];
      var segName = v ? mks[0][0] : mks[1][0];
      if (reduceMotion) anim.goToAndStop(endFrameOf(anim, segName, current.frames - 1), true);
      else playSeg(anim, segName);
    }

    function trigger(name, mapName) {
      if (!anim || !current) return;
      anim.loop = false;
      if (reduceMotion) {
        anim.goToAndStop(endFrameOf(anim, mapName, current.frames - 1), true);
        setFrameUI(anim.currentFrame);
      } else {
        playSeg(anim, mapName);
      }
    }

    function renderInputs() {
      inputsBox.innerHTML = '';
      var it = current;
      if (!it.inputs.length) {
        var tag = document.createElement('span');
        tag.className = 'hint-tag';
        tag.textContent = '无输入 · 循环播放';
        inputsBox.appendChild(tag);
        return;
      }
      it.inputs.forEach(function (inp) {
        var type = inp[0], name = inp[1], map = inp[2];
        if (type === 'trigger') {
          var b = document.createElement('button');
          b.type = 'button'; b.className = 'in-btn';
          b.setAttribute('aria-label', '触发 ' + name);
          b.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-play"></use></svg><span>触发 ' + name + '</span>';
          b.addEventListener('click', function () { trigger(name, map); });
          inputsBox.appendChild(b);
          var mt = document.createElement('span'); mt.className = 'input-map'; mt.textContent = '→ 标记段 ' + map;
          inputsBox.appendChild(mt);
        } else if (type === 'boolean') {
          var bb = document.createElement('button');
          bb.type = 'button'; bb.className = 'in-bool'; bb.setAttribute('data-input', name);
          bb.setAttribute('aria-pressed', 'false');
          bb.innerHTML = '<i class="bool-dot" aria-hidden="true"></i><span class="bool-label">' + name + ' = false</span>';
          bb.addEventListener('click', function () {
            var v = bb.getAttribute('aria-pressed') !== 'true';
            bb.setAttribute('aria-pressed', String(v));
            var lbl = bb.querySelector('.bool-label');
            if (lbl) lbl.textContent = name + ' = ' + (v ? 'true' : 'false');
            state.inputValues[name] = v;
            applyBoolean(name, v);
          });
          inputsBox.appendChild(bb);
          var bm = document.createElement('span'); bm.className = 'input-map'; bm.textContent = '→ ' + map;
          inputsBox.appendChild(bm);
        } else if (type === 'number') {
          var wrap = document.createElement('label');
          wrap.className = 'in-num'; wrap.setAttribute('data-num', name);
          var sp = document.createElement('span'); sp.textContent = name;
          var r = document.createElement('input');
          r.type = 'range'; r.min = '0'; r.max = '100'; r.step = '1'; r.value = '60';
          r.setAttribute('aria-label', '数值 ' + name + '，0 到 100');
          var o = document.createElement('output'); o.textContent = '60';
          r.addEventListener('input', function () {
            var v = Number(r.value);
            o.textContent = String(v);
            state.inputValues[name] = v;
            if (anim) { resetFull(); anim.goToAndStop(v, true); setFrameUI(v); }
          });
          wrap.appendChild(sp); wrap.appendChild(r); wrap.appendChild(o);
          inputsBox.appendChild(wrap);
          var nm = document.createElement('span'); nm.className = 'input-map'; nm.textContent = '→ 第 0–100 帧';
          inputsBox.appendChild(nm);
        }
      });
    }

    function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }

    function webSnippet(it) {
      var f = it.file, mks = it.markers || [], inputs = it.inputs || [];
      var trig = inputs.filter(function (x) { return x[0] === 'trigger'; })[0];
      var bool = inputs.filter(function (x) { return x[0] === 'boolean'; })[0];
      var num = inputs.filter(function (x) { return x[0] === 'number'; })[0];
      var L = [];
      L.push('<!-- 先加载 lottie_light.min.js 与 recolor.js -->');
      L.push('<div id="anim" style="width:120px;height:120px"></div>');
      L.push('<script>');
      L.push('fetch("' + f + '").then(r => r.json()).then(json => {');
      L.push('  const data = MP12.recolor(json, { primary: "#2F5BEA" }); // 换成你的品牌色');
      L.push('  const a = lottie.loadAnimation({');
      L.push('    container: document.getElementById("anim"),');
      L.push('    renderer: "svg", loop: ' + (it.loop ? 'true' : 'false') + ', autoplay: ' + (!inputs.length ? 'true' : 'false') + ',');
      L.push('    animationData: data');
      L.push('  });');
      if (trig) {
        var mk = mks[0];
        L.push('  const seg = name => {');
        L.push('    const m = a.markers.find(x => (x.payload?.name || x.name) === name);');
        L.push('    a.loop = false;');
        L.push('    a.playSegments([m.time, m.time + m.duration], true);');
        L.push('  };');
        L.push('  // 输入 ' + trig[1] + ' → 标记段 ' + trig[2] + '（第 ' + mk[1] + '–' + (mk[1] + mk[2]) + ' 帧）');
        L.push('  document.getElementById("anim").onclick = () => seg("' + trig[2] + '");');
      } else if (bool) {
        var segTrue = mks[0][0], segFalse = mks[1][0];
        if (bool[1] === 'isListening') {
          L.push('  // 布尔输入 isListening：true → 循环 listening，false → settle 收回');
          L.push('  const setListening = v => {');
          L.push('    a.loop = v;');
          L.push('    const name = v ? "listening" : "settle";');
          L.push('    const m = a.markers.find(x => (x.payload?.name || x.name) === name);');
          L.push('    a.playSegments([m.time, m.time + m.duration], true);');
          L.push('  };');
        } else {
          L.push('  // 布尔输入 ' + bool[1] + '：true → ' + segTrue + '，false → ' + segFalse);
          L.push('  const set' + cap(bool[1]) + ' = v => {');
          L.push('    a.loop = false;');
          L.push('    const name = v ? "' + segTrue + '" : "' + segFalse + '";');
          L.push('    const m = a.markers.find(x => (x.payload?.name || x.name) === name);');
          L.push('    a.playSegments([m.time, m.time + m.duration], true);');
          L.push('  };');
        }
      } else if (num) {
        L.push('  // 数值输入 ' + num[1] + '（0–100）直接定位到帧，不播放过程');
        L.push('  const set' + cap(num[1]) + ' = v => a.goToAndStop(Math.round(v), true);');
        L.push('  set' + cap(num[1]) + '(60);');
      } else {
        L.push('  // 无输入：自动循环播放；页面中设为 loop: ' + (it.loop ? 'true' : 'false'));
      }
      L.push('});');
      L.push('</' + 'script>');
      return L.join('\n');
    }

    function reactSnippet(it) {
      var comp = it.id.replace(/(^|-)(\w)/g, function (_, __, c) { return c.toUpperCase(); });
      var inputs = it.inputs || [], mks = it.markers || [];
      var trig = inputs.filter(function (x) { return x[0] === 'trigger'; })[0];
      var bool = inputs.filter(function (x) { return x[0] === 'boolean'; })[0];
      var num = inputs.filter(function (x) { return x[0] === 'number'; })[0];
      var L = [];
      L.push("import Lottie from 'lottie-react';");
      L.push("import { useRef } from 'react';");
      L.push("import data from './" + it.file + "';");
      L.push('');
      L.push('export function ' + comp + '() {');
      if (!trig && !bool && !num) {
        L.push('  return <Lottie animationData={data} loop={' + (it.loop ? 'true' : 'false') + '} autoplay style={{ width: 120 }} />;');
        L.push('}');
        return L.join('\n');
      }
      L.push('  const ref = useRef(null);');
      if (trig) {
        var m = mks[0];
        L.push('  // ' + trig[1] + ' → 标记段 ' + trig[2] + '（第 ' + m[1] + '–' + (m[1] + m[2]) + ' 帧）');
        L.push('  const play = () => {');
        L.push('    ref.current.loop = false;');
        L.push('    ref.current.playSegments([' + m[1] + ', ' + (m[1] + m[2]) + '], true);');
        L.push('  };');
        L.push('  return (');
        L.push('    <div style={{ width: 120 }} onClick={play}>');
        L.push('      <Lottie lottieRef={ref} animationData={data} loop={false} autoplay={false} />');
        L.push('    </div>');
        L.push('  );');
      } else if (bool) {
        var t = mks[0], f = mks[1];
        if (bool[1] === 'isListening') {
          L.push('  // isListening：true → 循环 listening，false → settle 收回');
          L.push('  const setListening = v => {');
          L.push('    ref.current.loop = v;');
          L.push('    ref.current.playSegments(v ? [' + t[1] + ', ' + (t[1] + t[2]) + '] : [' + f[1] + ', ' + (f[1] + f[2]) + '], true);');
          L.push('  };');
        } else {
          L.push('  // ' + bool[1] + '：true → ' + t[0] + '，false → ' + f[0]);
          L.push('  const set' + cap(bool[1]) + ' = v => {');
          L.push('    ref.current.loop = false;');
          L.push('    ref.current.playSegments(v ? [' + t[1] + ', ' + (t[1] + t[2]) + '] : [' + f[1] + ', ' + (f[1] + f[2]) + '], true);');
          L.push('  };');
        }
        L.push('  return (');
        L.push('    <div style={{ width: 120 }}>');
        L.push('      <Lottie lottieRef={ref} animationData={data} loop={false} autoplay={false} />');
        L.push('      <button onClick={() => set' + cap(bool[1]) + '(true)}>true</button>');
        L.push('      <button onClick={() => set' + cap(bool[1]) + '(false)}>false</button>');
        L.push('    </div>');
        L.push('  );');
      } else if (num) {
        L.push('  // ' + num[1] + '（0–100）直接定位到帧');
        L.push('  const set' + cap(num[1]) + ' = v => ref.current.goToAndStop(v, true);');
        L.push('  return (');
        L.push('    <div style={{ width: 120 }}>');
        L.push('      <Lottie lottieRef={ref} animationData={data} loop={false} autoplay={false} />');
        L.push('      <input type="range" min="0" max="100" defaultValue="60" onChange={e => set' + cap(num[1]) + '(+e.target.value)} />');
        L.push('    </div>');
        L.push('  );');
      }
      L.push('}');
      return L.join('\n');
    }

    function mpSnippet(it) {
      var inputs = it.inputs || [], mks = it.markers || [];
      var trig = inputs.filter(function (x) { return x[0] === 'trigger'; })[0];
      var bool = inputs.filter(function (x) { return x[0] === 'boolean'; })[0];
      var num = inputs.filter(function (x) { return x[0] === 'number'; })[0];
      var L = [];
      L.push('<!-- wxml -->');
      L.push('<canvas id="c" type="2d" style="width:120px;height:120px"></canvas>');
      L.push('');
      L.push('// js（未在微信开发者工具中实测）');
      L.push("const lottie = require('lottie-miniprogram');");
      L.push("const data = require('./" + it.id + ".js'); // 把 JSON 存成 module.exports = {...}");
      L.push('Page({ onReady() {');
      L.push("  wx.createSelectorQuery().select('#c').node(res => {");
      L.push('    const canvas = res.node; lottie.setup(canvas);');
      L.push('    this.a = lottie.loadAnimation({ loop: ' + (it.loop ? 'true' : 'false') + ', autoplay: ' + (!inputs.length ? 'true' : 'false') + ', animationData: data, rendererSettings: { context: canvas.getContext(\'2d\') } });');
      if (trig) {
        var m = mks[0];
        L.push('    // ' + trig[1] + ' → 播放标记段 ' + trig[2] + '：this.a.playSegments([' + m[1] + ', ' + (m[1] + m[2]) + '], true)');
      } else if (bool) {
        var t = mks[0], f = mks[1];
        L.push('    // ' + bool[1] + '：' + t[0] + ' [' + t[1] + ', ' + (t[1] + t[2]) + '] / ' + f[0] + ' [' + f[1] + ', ' + (f[1] + f[2]) + ']');
      } else if (num) {
        L.push('    // ' + num[1] + '（0–100）：this.a.goToAndStop(value, true)');
      }
      L.push('  }).exec();');
      L.push('} });');
      return L.join('\n');
    }

    function updateSnippet() {
      if (!current) return;
      var text = state.codeTab === 'react' ? reactSnippet(current) : (state.codeTab === 'mp' ? mpSnippet(current) : webSnippet(current));
      snippetEl.textContent = text;
    }

    function cleanupCodeTabAndSnippet() {
      updateSnippet();
    }

    function openItem(id, scroll) {
      if (!byId[id]) return;
      state.id = id;
      state.inputValues = defaultInputs(byId[id]);
      current = byId[id];
      state.speed = 1; spd.value = '1'; spdO.textContent = '1×';
      state.loop = !!current.loop;
      loopEl.checked = !!state.loop;
      loopEl.disabled = current.inputs.length > 0;
      loopEl.closest('.switch').classList.toggle('is-disabled', current.inputs.length > 0);
      loopEl.closest('.switch').title = current.inputs.length > 0 ? '有输入的素材由输入控制，不循环' : '循环播放';
      loadCurrent();
      if (scroll) {
        var pg = $('#stageViewport') || $('#playground');
        pg.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
        setTimeout(function () {
          if (stagePlay) stagePlay.focus({ preventScroll: true });
        }, reduceMotion ? 0 : 450);
      }
    }

    function setTheme(key) {
      state.themeKey = key;
      $$('.theme-pill', pgThemes).forEach(function (b) {
        b.setAttribute('aria-pressed', String(b.getAttribute('data-theme-key') === key));
      });
      loadCurrent();
    }

    codeTabs.forEach(function (b) {
      b.addEventListener('click', function () {
        state.codeTab = b.getAttribute('data-code');
        codeTabs.forEach(function (x) {
          var on = x === b;
          x.classList.toggle('is-active', on);
          x.setAttribute('aria-pressed', String(on));
        });
        updateSnippet();
      });
    });

    spd.addEventListener('input', function () {
      state.speed = Number(spd.value);
      spdO.textContent = state.speed + '×';
      if (anim) anim.setSpeed(state.speed);
    });
    scrub.addEventListener('input', function () {
      if (!anim || !current) return;
      var f = Math.max(0, Math.min(current.frames - 1, Number(scrub.value)));
      if (anim.firstFrame !== 0 || anim.totalFrames !== current.frames) resetFull();
      anim.goToAndStop(f, true);
      frO.textContent = f + ' / ' + current.frames;
    });
    loopEl.addEventListener('change', function () {
      state.loop = !!loopEl.checked;
      if (!anim || !current) return;
      if (!current.inputs.length) {
        anim.loop = state.loop;
        if (state.loop && !reduceMotion) anim.play();
        if (stageHint) stageHint.textContent = state.loop ? '循环播放中' : '点按重播';
      }
    });

    stagePlay.addEventListener('click', function () {
      if (!anim || !current) return;
      if (current.inputs.length) {
        var first = current.inputs[0];
        if (first[0] === 'trigger') trigger(first[1], first[2]);
        return;
      }
      if (!reduceMotion) {
        anim.loop = !!state.loop;
        anim.goToAndPlay(0, true);
      }
    });

    dl.addEventListener('click', function () {
      if (!current) return;
      var look = themeLook(state.themeKey);
      var s = JSON.stringify(MP12.recolor(PACK.files[state.id], look.map));
      var a = document.createElement('a');
      var blob = new Blob([s], { type: 'application/json' });
      a.href = URL.createObjectURL(blob);
      a.download = state.id + (state.themeKey === THEME_UI[0].key ? '' : '-' + themeMeta(state.themeKey).short) + '.json';
      document.body.appendChild(a);
      a.click();
      setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500);
    });

    copyBtn.addEventListener('click', function () {
      var text = snippetEl.textContent || '';
      var done = function (ok) {
        var label = copyBtn.querySelector('span');
        if (label) label.textContent = ok ? '已复制' : '请手动复制';
        clearTimeout(copyTimer);
        copyTimer = setTimeout(function () { if (label) label.textContent = '复制'; }, 1500);
      };
      var fallbackCopy = function () {
        try {
          var ta = document.createElement('textarea');
          ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
          document.body.appendChild(ta); ta.select();
          var ok = document.execCommand('copy');
          ta.remove(); return ok;
        } catch (e) { return false; }
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        var settled = false;
        var finish = function (ok) { if (settled) return; settled = true; done(ok); };
        navigator.clipboard.writeText(text).then(function () { finish(true); }, function () { finish(fallbackCopy()); });
        setTimeout(function () { if (!settled) finish(fallbackCopy()); }, 600);
      } else {
        done(fallbackCopy());
      }
    });

    // expose for mosaic cards
    MP.openAnim = function (id) { openItem(id, true); };
    window.MP = MP;

    openItem('like-heart', false);
    try {
      var qp = new URLSearchParams(window.location.search).get('anim');
      if (qp && byId[qp]) openItem(qp, false);
    } catch (e) {}
  })();

  /* mosaic open buttons */
  $$('[data-open-anim]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var id = btn.getAttribute('data-open-anim');
      if (MP && MP.openAnim) MP.openAnim(id);
      else {
        var pg = document.getElementById('playground');
        if (pg) pg.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
      }
    });
  });

  /* ---------------------------------------------------------- repos show more */
  var toggleRepos = $('#toggleRepos');
  if (toggleRepos) {
    var extraRepos = $$('.repo-item.is-extra');
    var reposOpen = false;
    var updateToggleLabel = function () {
      toggleRepos.innerHTML = (reposOpen ? '收起其余项目' : '展开其余 ' + extraRepos.length + ' 个项目') + '<svg class="icon" aria-hidden="true"><use href="#i-arrow-down"></use></svg>';
      toggleRepos.setAttribute('aria-expanded', String(reposOpen));
    };
    toggleRepos.addEventListener('click', function () {
      reposOpen = !reposOpen;
      extraRepos.forEach(function (el) { el.hidden = !reposOpen; });
      updateToggleLabel();
    });
  }

  /* ---------------------------------------------------------- reference filter */
  (function initRefs() {
    var tabs = $$('.ref-tab[data-ref-cat]');
    var items = $$('.ref-item');
    var search = $('#refSearch');
    var clear = $('#refClear');
    var count = $('#refCount');
    var empty = $('#refEmpty');
    if (!tabs.length || !items.length) return;
    var activeCat = '设计规范';

    function apply() {
      var q = (search && search.value || '').trim();
      var ql = q.toLowerCase();
      var cat = ql ? '全部' : activeCat;
      var shown = 0;
      items.forEach(function (el) {
        var okCat = cat === '全部' || el.getAttribute('data-cat') === cat;
        var okQ = !ql || (el.getAttribute('data-search') || '').indexOf(ql) !== -1;
        var show = okCat && okQ;
        el.hidden = !show;
        if (show) shown += 1;
      });
      tabs.forEach(function (b) {
        var on = !ql && b.getAttribute('data-ref-cat') === activeCat;
        b.classList.toggle('is-active', on);
        b.setAttribute('aria-pressed', String(on));
      });
      if (count) {
        count.textContent = ql
          ? '搜索「' + q + '」· 找到 ' + shown + ' / ' + items.length
          : '显示 ' + shown + ' / ' + items.length + ' · ' + activeCat;
      }
      if (empty) empty.hidden = shown !== 0;
      if (clear) clear.hidden = !ql;
    }
    tabs.forEach(function (b) {
      b.addEventListener('click', function () {
        activeCat = b.getAttribute('data-ref-cat');
        if (search && search.value) search.value = '';
        apply();
      });
    });
    if (search) search.addEventListener('input', apply);
    if (clear && search) clear.addEventListener('click', function () {
      search.value = '';
      apply();
      search.focus();
    });
    apply();
  })();

})();
