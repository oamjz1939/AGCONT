window.__ModuleLoader__.load({
  id: '@local/dsh-compact-ui',
  factory(require) {
    const React = require('react');
    const h = React.createElement;

    const PACKAGE_NAME = '@local/dsh-compact-ui';
    const ZOOM_MIN = 0.8;
    const ZOOM_MAX = 1.2;
    const ZOOM_STEP = 0.05;
    const KEY_ZOOM = 'dsh.compact-ui.zoom';
    const KEY_SPACING = 'dsh.compact-ui.spacing';
    const NS = 'compact-ui';

    const MESSAGES = {
      en: {
        label: 'Display & scale',
        compact: 'Compact spacing',
        compactDescription: 'Tightens sidebar rows and page whitespace.',
        zoom: 'Overall zoom',
        zoomDescription: 'Scales the whole interface, including menus and dialogs.',
        zoomOut: 'Zoom out',
        zoomIn: 'Zoom in',
        reset: 'Reset',
        note: 'Text size stays in Settings > Appearance.',
      },
      zh: {
        label: '显示与缩放',
        compact: '紧凑间距',
        compactDescription: '收紧侧栏列表、间距和页面留白。',
        zoom: '整体缩放',
        zoomDescription: '缩放整个界面，菜单和弹窗会一起缩放。',
        zoomOut: '缩小页面',
        zoomIn: '放大页面',
        reset: '重置',
        note: '字号仍由 Settings > Appearance 单独控制。',
      },
    };

    const scope = 'html[data-dsh-compact-ui="on"]';
    const spacingScope = `${scope}[data-dsh-compact-spacing="on"]`;
    const sidebarRoot = `${spacingScope} [class*="_root"]:not([class*="_collapsed"]):has(> [class*="_newSessionRow"]):has(> [class*="_scrollRegion"])`;
    const css = [
      '/* Overall zoom. Applied to body so the app root and its body portals follow it. */',
      '/* The viewport-sized box is scaled up by the inverse factor so the zoomed result still fills the window. */',
      `${scope} body {`,
      '  zoom: var(--dsh-compact-ui-zoom, 1);',
      '  width: var(--dsh-compact-ui-zoom-width, auto);',
      '  height: var(--dsh-compact-ui-zoom-height, auto);',
      '}',
      '/* A hidden Session panel leaves its dock reserve behind under zoom; release it so the conversation stays centered. */',
      `${scope}[data-dsh-compact-ui-zoomed="on"] [data-conversation-content][data-session-panel-reserve]:not(:has([data-session-panel])) { --dsh-chat-end-reserve: 0px; }`,
      '',
      '/* Sidebar spacing: row heights and gaps only. The rail and window chrome stay untouched. */',
      `${sidebarRoot} {`,
      '  --dsh-sidebar-inline-padding: 6px;',
      '  --dsh-sidebar-row-padding: 10px;',
      '  --dsh-sidebar-label-gap: 5px;',
      '}',
      `${sidebarRoot} [class*="_newSessionRow"] { margin-bottom: 4px; }`,
      `${sidebarRoot} [class*="_scrollRegion"] { margin-top: 2px; }`,
      `${sidebarRoot} [class*="_scrollArea"] { grid-template-rows: 4px max-content 2px max-content; }`,
      `${sidebarRoot} [class*="_panelList"] { gap: 1px; margin-bottom: 4px; }`,
      `${sidebarRoot} [class*="_panelRow"] { min-height: 30px; padding-block: 3px; }`,
      `${sidebarRoot} [class*="_sectionHeader"] { height: 32px; }`,
      `${sidebarRoot} [class*="_projectRow"],`,
      `${sidebarRoot} [class*="_sessionRow"] { height: 30px; }`,
      `${sidebarRoot} [class*="_groupSection"] + [class*="_groupSection"] { margin-top: 2px; }`,
      `${sidebarRoot} [class*="_flatList"] > :not(:first-child),`,
      `${sidebarRoot} [class*="_groupSection"] > :not(:first-child) { margin-top: 1px; }`,
      '',
      '/* Conversation whitespace only. Text, message internals and composer controls stay untouched. */',
      `${spacingScope} [data-phase] [class*="_header"]:has([class*="_tabs"]) { padding-top: 8px; min-height: 68px; }`,
      `${spacingScope} [data-phase] [class*="_header"]:has([class*="_tabs"]) [class*="_tabs"] { margin-top: 6px; }`,
      `${spacingScope} [data-phase] [class*="_header"]:has([class*="_tabs"]) [class*="_viewTabs"] { gap: 24px; }`,
      `${spacingScope} [class*="_scroll"]:has(> [class*="_column"][data-chat-flow]) { padding-top: 10px; padding-bottom: 10px; }`,
      `${spacingScope} [data-chat-flow] > [class*="_flowItem"][data-chat-group-part="response"] { --dsh-chat-flow-gap: 10px; }`,
      `${spacingScope} [class*="_composerHero"] { gap: 6px; padding-bottom: 16px; }`,
      '',
      '/* Display & scale section inside this plugin\'s Plugins > Settings tab. */',
      '.dcui-section {',
      '  display: flex; flex-direction: column; gap: 14px; box-sizing: border-box; width: 100%; padding: 16px;',
      '  border: 0.5px solid var(--dsw-alias-settings-card-stroke, var(--dsw-alias-border-l2));',
      '  border-radius: var(--dsw-radius-lg, 16px);',
      '  background: var(--dsw-alias-settings-card-fill, var(--dsw-alias-bg-layer-2));',
      '  color: var(--dsw-alias-label-primary);',
      '}',
      '.dcui-sectionHeader { display: flex; align-items: center; gap: 8px; min-width: 0; }',
      '.dcui-sectionIcon { flex: none; display: inline-flex; align-items: center; justify-content: center; color: var(--dsw-alias-label-secondary); }',
      '.dcui-sectionTitle { margin: 0; font-size: 14px; line-height: 20px; font-weight: 600; }',
      '.dcui-setting { display: flex; flex-direction: column; gap: 8px; min-width: 0; }',
      '.dcui-settingHead { display: flex; align-items: center; justify-content: space-between; gap: 16px; }',
      '.dcui-settingCopy { display: flex; flex-direction: column; gap: 2px; min-width: 0; }',
      '.dcui-label { font-size: 13px; line-height: 18px; font-weight: 500; color: var(--dsw-alias-label-primary); }',
      '.dcui-desc { font-size: 12px; line-height: 18px; color: var(--dsw-alias-label-secondary); }',
      '.dcui-zoomValue { flex: none; font-size: 13px; line-height: 18px; font-variant-numeric: tabular-nums; color: var(--dsw-alias-label-secondary); }',
      '.dcui-zoomRow { display: flex; align-items: center; gap: 10px; min-width: 0; }',
      '.dcui-zoomControl { flex: 1; min-width: 0; display: flex; align-items: center; gap: 8px; }',
      '.dcui-range { flex: 1; min-width: 0; height: 20px; margin: 0; accent-color: var(--dsw-alias-state-business-primary, var(--dsw-alias-brand-primary)); cursor: pointer; }',
      '.dcui-step {',
      '  flex: none; display: inline-flex; align-items: center; justify-content: center; width: 32px; height: 32px; padding: 0;',
      '  border: 0.5px solid var(--dsw-alias-border-l2); border-radius: var(--dsw-radius-sm, 8px);',
      '  background: transparent; color: var(--dsw-alias-label-primary); font: inherit; font-size: 18px; line-height: 1; cursor: pointer;',
      '}',
      '.dcui-step:disabled { opacity: 0.4; cursor: default; }',
      '.dcui-switch {',
      '  position: relative; flex: none; width: 40px; height: 24px; box-sizing: border-box; padding: 3px;',
      '  border: 0; border-radius: 999px; background: var(--dsw-alias-border-l2); cursor: pointer;',
      '  transition: background-color 120ms ease;',
      '}',
      '.dcui-switch[aria-checked="true"] { background: var(--dsw-alias-state-business-primary, var(--dsw-alias-brand-primary)); }',
      '.dcui-switchThumb {',
      '  display: block; width: 18px; height: 18px; border-radius: 50%; background: var(--dsw-alias-bg-base);',
      '  transform: translateX(0); transition: transform 120ms ease;',
      '}',
      '.dcui-switch[aria-checked="true"] .dcui-switchThumb { transform: translateX(16px); }',
      '.dcui-reset {',
      '  flex: none; padding: 6px 10px; border: 0; border-radius: var(--dsw-radius-sm, 8px);',
      '  background: transparent; color: var(--dsw-alias-label-secondary); font: inherit; font-size: 12px; line-height: 16px; cursor: pointer;',
      '}',
      '.dcui-reset:disabled { opacity: 0.45; cursor: default; }',
      '.dcui-note { margin: 0; font-size: 12px; line-height: 18px; color: var(--dsw-alias-label-tertiary); }',
      '.dcui-step:focus-visible, .dcui-switch:focus-visible, .dcui-reset:focus-visible {',
      '  outline: var(--dsw-focus-ring-width, 2px) solid var(--dsw-focus-ring-color, var(--dsw-alias-state-business-primary));',
      '  outline-offset: -2px;',
      '}',
      '@media (hover: hover) {',
      '  .dcui-step:not(:disabled):hover { background-color: var(--dsw-alias-interactive-bg-hover); }',
      '  .dcui-reset:not(:disabled):hover { background-color: var(--dsw-alias-interactive-bg-hover); color: var(--dsw-alias-label-primary); }',
      '}',
      '@media (max-width: 520px) {',
      '  .dcui-zoomRow { flex-wrap: wrap; }',
      '  .dcui-reset { margin-left: auto; }',
      '}',
      '@media (prefers-reduced-motion: reduce) { .dcui-switch, .dcui-switchThumb { transition: none; } }',
    ].join('\n');

    function clampZoom(value) {
      const number = Number(value);
      if (!Number.isFinite(number)) return 1;
      const stepped = Math.round(number / ZOOM_STEP) * ZOOM_STEP;
      return Math.min(ZOOM_MAX, Math.max(ZOOM_MIN, Math.round(stepped * 100) / 100));
    }

    function readZoom() {
      try {
        const raw = localStorage.getItem(KEY_ZOOM);
        return raw === null ? 1 : clampZoom(raw);
      } catch {
        return 1;
      }
    }

    function readSpacing() {
      try {
        return localStorage.getItem(KEY_SPACING) !== 'off';
      } catch {
        return true;
      }
    }

    const state = { zoom: readZoom(), spacing: readSpacing() };

    function saveSetting(key, value) {
      try {
        localStorage.setItem(key, value);
      } catch {
        /* Storage can be unavailable; the controls still work for this session. */
      }
    }

    function applyRootState(root) {
      root.setAttribute('data-dsh-compact-ui', 'on');
      if (state.zoom !== 1) root.setAttribute('data-dsh-compact-ui-zoomed', 'on');
      else root.removeAttribute('data-dsh-compact-ui-zoomed');
      if (state.spacing) root.setAttribute('data-dsh-compact-spacing', 'on');
      else root.removeAttribute('data-dsh-compact-spacing');
      root.style.setProperty('--dsh-compact-ui-zoom', String(state.zoom));
      if (state.zoom === 1) {
        root.style.removeProperty('--dsh-compact-ui-zoom-width');
        root.style.removeProperty('--dsh-compact-ui-zoom-height');
      } else {
        root.style.setProperty('--dsh-compact-ui-zoom-width', `${window.innerWidth / state.zoom}px`);
        root.style.setProperty('--dsh-compact-ui-zoom-height', `${window.innerHeight / state.zoom}px`);
      }
    }

    function SlidersIcon() {
      return h('svg', {
        viewBox: '0 0 16 16', width: 16, height: 16, fill: 'none', 'aria-hidden': true,
      },
      h('path', { d: 'M2 4h12M2 8h12M2 12h12', stroke: 'currentColor', strokeWidth: 1.4, strokeLinecap: 'round' }),
      h('circle', { cx: 5.5, cy: 4, r: 1.5, fill: 'currentColor' }),
      h('circle', { cx: 10.5, cy: 8, r: 1.5, fill: 'currentColor' }),
      h('circle', { cx: 6.5, cy: 12, r: 1.5, fill: 'currentColor' }));
    }

    return {
      inject: ['slots', 'locale'],
      apply(ctx) {
        let t = (key) => key;
        ctx.effect(() => {
          const disposeEnglish = ctx.locale.register(NS, 'en', MESSAGES.en);
          const disposeChinese = ctx.locale.register(NS, 'zh', MESSAGES.zh);
          t = ctx.locale.bind(NS);
          return () => {
            t = (key) => key;
            disposeEnglish();
            disposeChinese();
          };
        });

        const root = document.documentElement;
        ctx.effect(() => {
          const style = document.createElement('style');
          style.setAttribute('data-dsh-compact-ui-style', '');
          style.textContent = css;
          document.head.appendChild(style);
          const onResize = () => applyRootState(root);
          window.addEventListener('resize', onResize);
          applyRootState(root);
          return () => {
            window.removeEventListener('resize', onResize);
            style.remove();
            root.removeAttribute('data-dsh-compact-ui');
            root.removeAttribute('data-dsh-compact-ui-zoomed');
            root.removeAttribute('data-dsh-compact-spacing');
            root.style.removeProperty('--dsh-compact-ui-zoom');
            root.style.removeProperty('--dsh-compact-ui-zoom-width');
            root.style.removeProperty('--dsh-compact-ui-zoom-height');
          };
        });

        function BundleSettings(props) {
          const [, rerender] = React.useReducer(count => count + 1, 0);
          React.useEffect(() => ctx.locale.subscribe(rerender), []);

          const subject = props.subject;
          if (!subject || subject.kind !== 'bundle' || subject.pkg.name !== PACKAGE_NAME) return null;

          function setZoom(next) {
            state.zoom = clampZoom(next);
            saveSetting(KEY_ZOOM, String(state.zoom));
            applyRootState(root);
            rerender();
          }

          function toggleSpacing() {
            state.spacing = !state.spacing;
            saveSetting(KEY_SPACING, state.spacing ? 'on' : 'off');
            applyRootState(root);
            rerender();
          }

          const percent = Math.round(state.zoom * 100);
          const zoomLabelId = 'dsh-compact-ui-zoom-label';
          const compactLabelId = 'dsh-compact-ui-compact-label';

          return h('section', { className: 'dcui-section', 'aria-labelledby': 'dsh-compact-ui-title' },
            h('div', { className: 'dcui-sectionHeader' },
              h('span', { className: 'dcui-sectionIcon' }, h(SlidersIcon)),
              h('h3', { id: 'dsh-compact-ui-title', className: 'dcui-sectionTitle' }, t('label'))),
            h('div', { className: 'dcui-setting' },
              h('div', { className: 'dcui-settingHead' },
                h('div', { className: 'dcui-settingCopy' },
                  h('span', { id: compactLabelId, className: 'dcui-label' }, t('compact')),
                  h('span', { className: 'dcui-desc' }, t('compactDescription'))),
                h('button', {
                  type: 'button', role: 'switch', className: 'dcui-switch', 'aria-checked': state.spacing,
                  'aria-labelledby': compactLabelId, onClick: toggleSpacing,
                }, h('span', { className: 'dcui-switchThumb' })))),
            h('div', { className: 'dcui-setting' },
              h('div', { className: 'dcui-settingHead' },
                h('div', { className: 'dcui-settingCopy' },
                  h('span', { id: zoomLabelId, className: 'dcui-label' }, t('zoom')),
                  h('span', { className: 'dcui-desc' }, t('zoomDescription'))),
                h('span', { className: 'dcui-zoomValue' }, `${percent}%`)),
              h('div', { className: 'dcui-zoomRow' },
                h('div', { className: 'dcui-zoomControl' },
                  h('button', {
                    type: 'button', className: 'dcui-step', 'aria-label': t('zoomOut'), title: t('zoomOut'),
                    disabled: percent <= ZOOM_MIN * 100, onClick: () => setZoom(state.zoom - ZOOM_STEP),
                  }, '\u2212'),
                  h('input', {
                    type: 'range', className: 'dcui-range', min: ZOOM_MIN * 100, max: ZOOM_MAX * 100, step: ZOOM_STEP * 100,
                    value: percent, 'aria-labelledby': zoomLabelId, 'aria-valuetext': `${percent}%`,
                    onChange: event => setZoom(Number(event.target.value) / 100),
                  }),
                  h('button', {
                    type: 'button', className: 'dcui-step', 'aria-label': t('zoomIn'), title: t('zoomIn'),
                    disabled: percent >= ZOOM_MAX * 100, onClick: () => setZoom(state.zoom + ZOOM_STEP),
                  }, '+')),
                h('button', {
                  type: 'button', className: 'dcui-reset', disabled: percent === 100, onClick: () => setZoom(1),
                }, t('reset')))),
            h('p', { className: 'dcui-note' }, t('note')));
        }

        ctx.slots.inject('plugins.bundle.settings', () => ctx.slots.register({
          name: 'plugins.bundle.settings', id: 'compact-ui', order: 20, label: () => t('label'),
        }, BundleSettings));
      },
    };
  },
});
