/* Draft protocol interpreter. Input assertions are not independently verified. */
export function assess(spec, observations, protocolIds=null){
  const known=new Set(spec.protocols.flatMap(p=>p.requirements.map(r=>r.fact)));
  const protocols=new Map(spec.protocols.map(p=>[p.id,p])),selected=protocolIds===null?[...protocols.keys()]:protocolIds;
  if(!Array.isArray(selected)||!selected.length||new Set(selected).size!==selected.length||selected.some(id=>!protocols.has(id)))throw Error('Select distinct known protocols');
  if(!Array.isArray(observations))throw Error('observations must be a list');
  const byFact=new Map();for(const row of observations){
    if(!row||!known.has(row.fact)||typeof row.value!=='boolean')throw Error('Known fact and Boolean value required; omit unobserved facts');
    if(['source_id','locator','excerpt'].some(k=>typeof row[k]!=='string'||!row[k].trim()))throw Error('Each observation needs source_id, locator and excerpt');
    if(!byFact.has(row.fact))byFact.set(row.fact,[]);byFact.get(row.fact).push(row);
  }
  const results=[],proposals=[];
  for(const pid of selected){const p=protocols.get(pid),missing=[],matched=[],contrary=[],conflicts=[];
    for(const rule of p.requirements){const rows=byFact.get(rule.fact)||[],values=new Set(rows.map(r=>r.value)),item={fact:rule.fact,expected:rule.expected,observations:rows};
      if(values.size>1)conflicts.push(item);else if(!values.size)missing.push(item);else if([...values][0]===rule.expected)matched.push(item);else contrary.push(item);
    }
    const state=conflicts.length?'conflicting-evidence':contrary.length?'not-supported-under-protocol':missing.length?'insufficient-evidence':'supported-under-protocol';
    for(const item of (conflicts.length?conflicts:state==='insufficient-evidence'?missing:[])){const r=p.requirements.find(r=>r.fact===item.fact);proposals.push({protocol_id:pid,fact:r.fact,action:conflicts.length?'resolve-conflict':'inspect-missing-requirement',question:r.question,required_artifact:r.artifact,cost_order:r.cost_order});}
    results.push({protocol_id:pid,mode_id:p.mode_id,state,matched,missing,counterevidence:contrary,conflicts,normative_relevance:p.normative_relevance,ethical_verdict:'not-assessed'});
  }
  proposals.sort((a,b)=>(a.action==='resolve-conflict'?0:1)-(b.action==='resolve-conflict'?0:1)||a.cost_order-b.cost_order||(a.protocol_id<b.protocol_id?-1:a.protocol_id>b.protocol_id?1:0)||(a.fact<b.fact?-1:a.fact>b.fact?1:0));
  return {version:spec.version,scope:spec.scope,results,next_check:proposals[0]||null,limit:'Output depends on manually coded observations and authored rules. It does not verify sources, construct validity or an ethical breach.'};
}
