/*
 * vibe-video HyperFrames 运行时（frozen：逐字节同模板，verify_skeleton.py 执法）。
 *
 * 数据面只有 hf_compile.py 注入的 window.__VV__（帧号；时间轴算法是 scripts/timeline.py，
 * 与 Remotion 的 timing.ts 同构）。本文件只做三件事：帧号换秒；在根时间线上搭 chrome
 * （字幕字号拟合与淡入、幕间呼吸、章节进度条）；给场景子合成提供 VV.scene() 注册入口。
 *
 * seek 纪律：HyperFrames 逐帧 seek 渲染，只许补间与 set，不用回调、墙钟与随机数；同一属性
 * 的多段补间一律 fromTo 加 immediateRender:false，任意 seek 顺序得到同一帧。
 * 几何常量与 Remotion 骨架同值，改一边须同步另一边。
 */
(function () {
  "use strict";

  var DATA = window.__VV__;
  if (!DATA) {
    throw new Error("vv-runtime: 缺 window.__VV__（index.html 须由 hf_compile.py 生成，勿手写）");
  }
  var FPS = DATA.fps;
  function sec(frames) {
    return frames / FPS;
  }

  // 字幕（同 Subtitle.tsx zh 档：恒单行，fitText 后钳在 30 到 44px）
  // ZH_SINGLE_LINE：zh 无两行回退（check_script.py 的字幕宽度门认这个标记）
  var SUB_CONTENT_WIDTH = 1600 - 36 * 2;
  var SUB_MAX_FONT = 44;
  var SUB_MIN_FONT = 30;
  var SUB_FADE_FRAMES = 4;
  var FIT_SAMPLE_SIZE = 100; // 同 @remotion/layout-utils fitText 的 sampleSize

  // 章节进度条（同 ChapterProgress.tsx）
  var STRIP_W = 1920 - 4 * 2;
  var SEG_GAP = 8;
  var TITLE_PAD_X = 14;
  var MIN_SEG_FOR_TEXT = 64;
  var FADE_IN_FRAMES = 12;
  var FADE_OUT_MAX = 30;

  // 先把 chrome 与场景常用的字重全部载入再搭时间线：字号拟合要量真实字形宽度
  var FONT_PROBES = [
    '400 44px "VV Sans"',
    '500 44px "VV Sans"',
    '600 44px "VV Sans"',
    '400 44px "VV Serif"',
    '700 44px "VV Serif"',
    '400 15px "VV Mono"',
    '500 15px "VV Mono"',
  ];
  var ready = Promise.all(
    FONT_PROBES.map(function (font) {
      return document.fonts.load(font, "永A1").then(
        function (faces) {
          if (!faces.length) {
            console.error("vv-runtime: 字体未命中 " + font + "（local() 只在 macOS 成立，见 08b）");
          }
        },
        function (err) {
          console.error("vv-runtime: 字体加载失败 " + font + "：" + err);
        }
      );
    })
  );

  function register(id, tl) {
    window.__timelines = window.__timelines || {};
    window.__timelines[id] = tl;
  }

  function sceneData(id) {
    for (var i = 0; i < DATA.scenes.length; i++) {
      if (DATA.scenes[i].scene === id) {
        return DATA.scenes[i];
      }
    }
    throw new Error("vv-runtime: manifest 里没有幕 " + id);
  }

  // 本幕句级时点（秒，子合成局部时间）。w() 同 Remotion beatWindow：句 id 区间含端点。
  // 调用形态 w('p1-01', 'p1-03') 是 check_script.py --check-scenes 的解析契约，勿改名。
  function beatHelpers(sc) {
    var byId = {};
    sc.sentences.forEach(function (s) {
      byId[s.id] = s;
    });
    function find(id) {
      var s = byId[id];
      if (!s) {
        throw new Error("VV.scene(" + sc.scene + "): 本幕没有句 id " + id + "（同 beatWindow，只取本幕句子）");
      }
      return s;
    }
    return {
      w: function (fromId, toId) {
        var a = find(fromId);
        var b = find(toId === undefined ? fromId : toId);
        return { start: sec(a.from - sc.from), dur: sec(b.from + b.dur - a.from) };
      },
      at: function (id) {
        return sec(find(id).from - sc.from);
      },
      dur: function (id) {
        return sec(find(id).dur);
      },
    };
  }

  function compositionRoot(id) {
    var nodes = document.querySelectorAll('[data-composition-id="' + id + '"]');
    if (!nodes.length) {
      throw new Error("VV.scene: 找不到子合成根 " + id);
    }
    return nodes[nodes.length - 1];
  }

  // 场景注册：字体就绪后建时间线、交给场景填补间，最后才注册（先注册空时间线会被当成已就绪）
  function scene(id, build) {
    var sc = sceneData(id);
    ready.then(function () {
      var tl = gsap.timeline({ paused: true });
      var root = compositionRoot(id);
      var h = beatHelpers(sc);
      build({
        tl: tl,
        root: root,
        q: function (sel) {
          return root.querySelector(sel);
        },
        qa: function (sel) {
          return Array.prototype.slice.call(root.querySelectorAll(sel));
        },
        w: h.w,
        at: h.at,
        dur: h.dur,
        sec: sec,
        fps: FPS,
        data: DATA,
      });
      register(id, tl);
    });
  }

  function cssVar(name) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  }

  // 同 @remotion/layout-utils measureText：inline-block、white-space:pre 的离屏 span 量宽
  function measureWidth(text) {
    var node = document.createElement("span");
    node.style.fontFamily = cssVar("--vv-sans");
    node.style.display = "inline-block";
    node.style.position = "absolute";
    node.style.top = "-10000px";
    node.style.whiteSpace = "pre";
    node.style.fontSize = FIT_SAMPLE_SIZE + "px";
    node.style.fontWeight = "500";
    node.innerText = text;
    document.body.appendChild(node);
    var width = node.getBoundingClientRect().width;
    document.body.removeChild(node);
    return width;
  }

  function subtitles(tl) {
    DATA.scenes.forEach(function (sc) {
      sc.sentences.forEach(function (s) {
        var host = document.getElementById("vv-sub-" + s.id);
        if (!host) {
          return;
        }
        var el = host.firstElementChild;
        var fitted = (SUB_CONTENT_WIDTH / measureWidth(el.textContent)) * FIT_SAMPLE_SIZE;
        el.style.fontSize = Math.max(SUB_MIN_FONT, Math.min(SUB_MAX_FONT, fitted)) + "px";
        tl.fromTo(
          el,
          { opacity: 0 },
          { opacity: 1, duration: sec(SUB_FADE_FRAMES), ease: "none", immediateRender: false },
          sec(s.from)
        );
      });
    });
  }

  // 幕间呼吸（同 SceneFade）：首幕不淡入、末幕不淡出，只花幕间既有静默
  function sceneFades(tl) {
    var n = DATA.scenes.length;
    var fade = DATA.fadeFrames;
    DATA.scenes.forEach(function (sc, i) {
      var host = document.getElementById("vv-scene-" + sc.scene);
      if (!host || !fade) {
        return;
      }
      if (i > 0) {
        tl.fromTo(
          host,
          { opacity: 0 },
          { opacity: 1, duration: sec(fade), ease: "none", immediateRender: false },
          sec(sc.from)
        );
      }
      if (i < n - 1) {
        tl.fromTo(
          host,
          { opacity: 1 },
          { opacity: 0, duration: sec(fade), ease: "none", immediateRender: false },
          sec(sc.from + sc.dur - fade)
        );
      }
    });
  }

  function titleOf(scene) {
    for (var i = 0; i < DATA.chapters.length; i++) {
      if (DATA.chapters[i].scene === scene) {
        return DATA.chapters[i].title || "";
      }
    }
    return "";
  }

  function segLabel(label, mono, width) {
    var el = document.createElement("div");
    el.className = mono ? "vv-seg-label vv-mono" : "vv-seg-label";
    el.style.width = width + "px";
    el.textContent = label;
    return el;
  }

  // 章节进度条（同 ChapterProgress）：段 i 占 [from_i, from_{i+1})，末段吞到片尾；填充线性
  function progress(tl) {
    var strip = document.getElementById("vv-progress");
    if (!strip || !DATA.chapters.length || !DATA.scenes.length) {
      return;
    }
    var total = DATA.total;
    var scenes = DATA.scenes;
    var segs = scenes.map(function (s, i) {
      return { scene: s.scene, from: s.from, to: i + 1 < scenes.length ? scenes[i + 1].from : total };
    });
    var sum = segs.reduce(function (a, s) {
      return a + s.to - s.from;
    }, 0);
    var scale = (STRIP_W - SEG_GAP * (segs.length - 1)) / sum;
    var textColor = cssVar("--text");
    var dimColor = cssVar("--dim");
    var x = 0;
    segs.forEach(function (s, i) {
      var w = (s.to - s.from) * scale;
      var title = titleOf(s.scene);
      var label = title || s.scene;
      var mono = !title;
      var seg = document.createElement("div");
      seg.className = "vv-seg";
      seg.style.left = x + "px";
      seg.style.width = w + "px";
      var track = document.createElement("div");
      track.className = "vv-seg-track";
      track.style.width = w + "px";
      seg.appendChild(track);
      var under = null;
      if (w >= MIN_SEG_FOR_TEXT) {
        under = segLabel(label, mono, w - TITLE_PAD_X * 2);
        seg.appendChild(under);
      }
      var fill = document.createElement("div");
      fill.className = "vv-seg-fill";
      var fillBg = document.createElement("div");
      fillBg.className = "vv-seg-fill-bg";
      fillBg.style.width = w + "px";
      fill.appendChild(fillBg);
      if (w >= MIN_SEG_FOR_TEXT) {
        fill.appendChild(segLabel(label, mono, w - TITLE_PAD_X * 2));
      }
      seg.appendChild(fill);
      strip.appendChild(seg);
      x += w + SEG_GAP;

      tl.fromTo(
        fill,
        { width: 0 },
        { width: w, duration: sec(s.to - s.from), ease: "none", immediateRender: false },
        sec(s.from)
      );
      // 未填侧文字：当前章 text、其余 dim；片头引导段算第一章，片尾钳在末章
      if (under) {
        if (i === 0) {
          under.style.color = textColor;
        } else {
          tl.set(under, { color: textColor }, sec(s.from));
        }
        if (i < segs.length - 1) {
          tl.set(under, { color: dimColor }, sec(s.to));
        }
      }
    });

    var last = scenes[scenes.length - 1];
    var fadeOut = Math.max(1, Math.min(total - (last.from + last.dur), FADE_OUT_MAX));
    tl.fromTo(strip, { opacity: 0 }, { opacity: 1, duration: sec(FADE_IN_FRAMES), ease: "none" }, 0);
    tl.fromTo(
      strip,
      { opacity: 1 },
      { opacity: 0, duration: sec(fadeOut), ease: "none", immediateRender: false },
      sec(total - fadeOut)
    );
  }

  function boot() {
    ready.then(function () {
      var tl = gsap.timeline({ paused: true });
      subtitles(tl);
      sceneFades(tl);
      progress(tl);
      register(DATA.root, tl);
    });
  }

  window.VV = { scene: scene, boot: boot, ready: ready, sec: sec, data: DATA };
})();
