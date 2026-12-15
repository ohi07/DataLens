import Papa from 'papaparse'

export function parse(text) {
  const {data, errors} = Papa.parse(text, {skipEmptyLines:true, delimitersToGuess:[',',';','\t','|']})
  if (errors.some(e=>e.type==='Quotes')) throw Error('Check quoted fields.')
  const names = (data.shift()||[]).map(s=>s.trim())
  if (!names.length || names.includes('') || new Set(names).size!==names.length)
    throw Error('Use unique, non-empty headers.')
  if (!data.length || data.some(r=>r.length!==names.length))
    throw Error('Check the delimiter and number of fields in each row.')
  if (names.length>200 || data.length*names.length>1000000)
    throw Error('Limit the file to 200 columns and one million cells.')
  return {names, data}
}

export const valid = s => s.trim()!=='' && Number.isFinite(Number(s))
export const mean = a => a.reduce((s,v)=>s+v,0)/a.length
export function profile(rows,i) {
  const values = rows.map(r=>r[i]).filter(v=>v.trim())
  const result = {missing:rows.length-values.length, distinct:new Set(values).size}
  if (!values.length || !values.every(valid)) return result
  const sorted = values.map(Number).sort((a,b)=>a-b)
  function q(p) {
    const t=(sorted.length-1)*p, k=Math.floor(t)
    return sorted[k]+(t-k)*(sorted[Math.ceil(t)]-sorted[k])
  }
  const a=q(.25), b=q(.75), d=1.5*(b-a)
  return {...result, avg:mean(sorted), median:q(.5), min:sorted[0], max:sorted.at(-1),
    flags:sorted.filter(v=>v<a-d||v>b+d).length}
}

export function fit(pairs) {
  if (pairs.length<3) return null
  const x=mean(pairs.map(p=>p[0])), y=mean(pairs.map(p=>p[1]))
  let xx=0,yy=0,xy=0
  for (const [a,b] of pairs) {
    xx+=(a-x)**2
    yy+=(b-y)**2
    xy+=(a-x)*(b-y)
  }
  if (!xx || !yy) return null
  const slope=xy/xx
  return {slope, intercept:y-slope*x, r:xy/Math.sqrt(xx*yy)}
}

// Deterministic farthest-point seeds on standardized coordinates.
export function cluster(pairs,k) {
  const cols=[0,1].map(i=>pairs.map(p=>p[i]))
  const mu=cols.map(mean), sd=cols.map((c,i)=>Math.sqrt(mean(c.map(v=>(v-mu[i])**2))))
  if (sd.some(v=>!v)) return null
  const z=pairs.map(p=>p.map((v,i)=>(v-mu[i])/sd[i]))
  const centers=[z[0]]
  const distances=p=>centers.map(c=>(c[0]-p[0])**2+(c[1]-p[1])**2)
  while (centers.length<k) {
    let best=0, candidate
    for (const p of z) {
      const d=Math.min(...distances(p))
      if (d>best) { best=d; candidate=p }
    }
    if (!candidate) return null
    centers.push(candidate)
  }
  let labels=[]
  for (let step=0;step<40;step++) {
    const next=z.map(p=>{const d=distances(p); return d.indexOf(Math.min(...d))})
    if (next.every((v,i)=>v===labels[i])) break
    labels=next
    for(let j=0;j<k;j++) {
      const group=z.filter((_,i)=>labels[i]===j)
      if (!group.length) return null
      centers[j]=[0,1].map(i=>mean(group.map(p=>p[i])))
    }
  }
  return labels
}

export function histogram(values) {
  const min=values.reduce((m,v)=>Math.min(m,v),Infinity)
  const max=values.reduce((m,v)=>Math.max(m,v),-Infinity)
  if(min===max) return [[String(min),values.length]]
  const n=Math.min(8,Math.ceil(Math.sqrt(values.length)))
  const width=(max-min)/n
  const bars=Array.from({length:n},(_,i)=>{
    const edge=j=>Number((min+j*width).toPrecision(5))
    return ['['+edge(i)+', '+edge(i+1)+(i===n-1?']':')'),0]
  })
  for(const v of values) bars[Math.min(n-1,Math.floor((v-min)/width))][1]++
  return bars
}
