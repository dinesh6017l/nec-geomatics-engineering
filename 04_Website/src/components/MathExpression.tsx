import { useEffect, useState } from 'react';
import 'katex/dist/katex.min.css';
import { renderMath } from './mathRuntime';

export function MathExpression({ latex, display = false, label }: { latex: string; display?: boolean; label?: string }) {
  const [html,setHtml]=useState('');
  useEffect(()=>{let active=true;void renderMath(latex,display).then(value=>{if(active)setHtml(value)}).catch(()=>{if(active)setHtml('')});return()=>{active=false}},[latex,display]);
  return <span className={display ? 'math-display' : 'math-inline'} role="math" aria-label={label || latex} dangerouslySetInnerHTML={{ __html: html }} />;
}
