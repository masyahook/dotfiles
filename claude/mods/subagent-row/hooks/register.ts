import type { Register } from 'claude-code';

const CYAN = '\x1b[36m';
const GREEN = '\x1b[32m';
const YELLOW = '\x1b[33m';
const RED = '\x1b[31m';
const RESET = '\x1b[0m';

/** Turn "claude-haiku-4-5-20251001" into "Haiku 4.5". */
function prettyModel(id: string): string {
  const [family, ...versions] = id.replace(/^claude-/, '').replace(/-\d{8}$/, '').split('-');
  if (!family) return id;
  const name = family.charAt(0).toUpperCase() + family.slice(1);
  return versions.length ? `${name} ${versions.slice(0, 2).join('.')}` : name;
}

/** Account label from the config dir name: ".claude" -> "default", ".claude-x" -> "x". */
function accountName(configDir: string | undefined): string {
  const base = (configDir ?? '.claude').replace(/\/+$/, '').split('/').pop() ?? '.claude';
  if (base === '.claude') return 'default';
  return base.startsWith('.claude-') ? base.slice('.claude-'.length) : base;
}

export const register: Register = (on) => {
  let account = 'default';

  on('session.start', async ($, e, next) => {
    account = accountName(await $.env.get('CLAUDE_CONFIG_DIR'));
    return next(e);
  });

  on('ui.render', { component: 'AgentRow' }, ($, e, next) => {
    const a = e.props;
    const model = prettyModel(a.model ?? '?');
    const effort = a.effort !== undefined ? ` (${a.effort})` : '';
    const pct = a.contextWindowSize ? Math.floor((a.tokenCount * 100) / a.contextWindowSize) : 0;
    const color = pct >= 90 ? RED : pct >= 70 ? YELLOW : GREEN;
    const filled = Math.min(10, Math.floor(pct / 10));
    const bar = '█'.repeat(filled) + '░'.repeat(10 - filled);
    const dir = a.cwd ? ` 📁 ${a.cwd.split('/').pop()}` : '';
    const body = `${CYAN}[${model}${effort} | ${account}]${RESET}${dir} ${color}${bar}${RESET} ${pct}%`;
    return next({ ...e, props: { ...a, body } });
  });
};
