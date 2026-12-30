import { useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import { renderMath } from './mathRuntime';

const expression = /(\\\[([\s\S]+?)\\\]|\\\(([\s\S]+?)\\\)|\$\$([\s\S]+?)\$\$|\$([^$\n]+)\$)/g;
export function MathText({ text }: { text: string }) {
  const [parts,setParts]=useState<ReactNode[]>([text]);
  useEffect(()=>{let active=true;const build=async()=>{const out:React.ReactNode[]=[];let last=0;expression.lastIndex=0;let match:RegExpExecArray|null;
    while((match=expression.exec(text))){if(match.index>last)out.push(text.slice(last,match.index));const latex=match[2]||match[3]||match[4]||match[5]||'';const display=Boolean(match[2]||match[4]);
      try{out.push(<span key={`${match.index}-${latex}`} className={display?'math-display':'math-inline'} dangerouslySetInnerHTML={{__html:await renderMath(latex,display)}}/>);}catch{out.push(text.slice(match.index,expression.lastIndex));}
      last=expression.lastIndex;
    }
    if(last<text.length)out.push(text.slice(last));if(active)setParts(out);
  };void build();return()=>{active=false}},[text]);
  return <>{parts}</>;
}
