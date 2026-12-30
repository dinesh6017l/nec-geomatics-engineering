export async function renderMath(latex: string, displayMode = false) {
  const module = await import('katex');
  return module.default.renderToString(latex, { displayMode, throwOnError: false, strict: 'ignore' });
}
