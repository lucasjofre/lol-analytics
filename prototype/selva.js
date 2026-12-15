// BR1_3314453300: cumulative jungle CS, XP, estimated epic CS for the interval.
const farm = kha ? khazix.farm : [
[[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0]],
[[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0],[0,0,0]],
[[0,341,0],[10,626,0],[0,682,0],[0,402,0],[0,402,0],[0,734,0],[8,501,0],[0,682,0],[0,362,0],[0,362,0]],
[[0,974,0],[20,1011,0],[0,1253,0],[0,693,0],[0,755,0],[0,1088,0],[20,1036,0],[0,1315,0],[0,814,0],[0,814,0]],
[[0,1594,0],[28,1318,0],[0,1824,0],[0,1125,0],[0,1180,0],[0,1615,0],[28,1318,0],[0,1824,0],[0,1125,0],[0,1125,0]],
[[0,1935,0],[32,1655,0],[0,2320,0],[0,1527,0],[0,1521,0],[0,2515,0],[36,1731,0],[0,2227,0],[0,1562,0],[0,1407,0]],
[[0,2568,0],[40,2071,0],[0,2866,0],[0,1765,0],[0,1729,0],[0,3086,0],[42,2077,0],[0,2787,0],[0,1849,0],[0,1786,0]],
[[0,3139,0],[44,2549,0],[0,3523,0],[0,2217,0],[0,2212,0],[0,3719,0],[52,2609,0],[0,3358,0],[0,2179,0],[0,2117,0]],
[[0,3697,0],[44,2637,0],[0,3746,0],[0,2592,0],[0,2494,0],[0,4339,0],[56,2822,0],[0,3792,0],[0,2604,0],[0,2480,0]],
[[0,4722,0],[48,2930,0],[0,4443,0],[0,2894,0],[0,2702,0],[0,4910,0],[64,3179,4],[0,4270,0],[0,2894,0],[0,2770,0]],
[[0,5218,0],[56,3400,4],[0,5228,0],[0,3204,0],[0,3089,0],[0,5295,0],[72,3629,0],[0,4611,0],[0,3279,0],[0,3062,0]],
[[0,5590,0],[66,3936,2],[0,5507,0],[0,3751,0],[0,3420,0],[0,5667,0],[80,4107,0],[0,5054,0],[0,3790,0],[0,3511,0]],
[[0,6401,0],[70,4406,0],[0,6090,0],[0,4326,0],[0,4012,0],[0,5698,0],[84,4636,0],[0,5820,0],[0,4020,0],[0,3803,0]],
[[0,7377,0],[70,4703,0],[0,6462,0],[0,4773,0],[0,4555,0],[0,7689,0],[95,5680,0],[0,5913,0],[0,4475,0],[0,3903,0]],
[[0,7542,0],[70,4810,0],[0,6741,0],[0,5438,0],[0,4865,0],[0,8137,0],[95,5722,0],[0,6688,0],[0,5034,0],[0,4329,0]],
[[0,7974,0],[78,5491,4],[0,7851,0],[0,6013,0],[0,5283,0],[0,8874,0],[103,6225,0],[0,6750,0],[0,5375,0],[0,4329,0]],
[[0,8603,0],[78,6296,0],[0,8408,0],[0,6799,0],[0,5874,0],[0,9625,0],[111,6725,0],[0,7248,0],[0,5788,0],[0,4470,0]],
[[0,9154,0],[82,6835,0],[0,8963,0],[0,7082,0],[0,6205,0],[0,11132,0],[119,7152,0],[0,7372,0],[0,6266,0],[0,4609,0]],
[[0,9592,0],[90,7651,0],[0,9673,0],[0,7805,0],[0,7421,0],[0,11310,0],[119,7329,0],[0,8013,0],[0,6637,0],[0,4974,0]],
[[0,9853,0],[102,8566,0],[0,9858,0],[0,8201,0],[0,7697,0],[0,12116,0],[123,7759,0],[0,8797,0],[0,7137,0],[0,5349,0]],
[[0,11824,0],[106,8799,0],[0,10315,0],[0,8327,0],[0,8155,0],[4,12984,0],[123,7861,0],[0,9528,0],[0,7372,0],[0,5439,0]],
[[0,12782,0],[114,9647,4],[0,10315,0],[0,8327,0],[0,8155,0],[4,13102,0],[131,8911,0],[0,10066,0],[0,8176,0],[0,6010,0]],
[[0,12782,0],[118,9842,0],[0,10315,0],[0,8619,0],[0,8155,0],[4,13560,0],[135,9347,0],[0,10792,0],[0,8677,0],[0,6676,0]],
[[0,13857,0],[126,10340,0],[0,11552,0],[0,8898,0],[0,8957,0],[4,14193,0],[143,9912,0],[0,11821,0],[0,9279,0],[0,6676,0]],
[[0,13857,0],[126,10390,0],[0,11602,0],[0,9138,0],[0,9070,0],[4,14690,0],[151,11165,0],[0,11821,0],[0,9620,0],[0,7390,0]],
[[0,14456,0],[130,10721,0],[0,11697,0],[0,9193,0],[0,9338,0],[8,15534,0],[155,12066,0],[0,12519,0],[0,10123,0],[0,8292,0]],
[[0,14881,0],[130,10781,0],[0,11975,0],[0,9361,0],[0,9813,0],[8,16215,0],[158,12775,0],[0,12800,0],[0,10467,0],[0,9050,0]],
[[0,15392,0],[130,10781,0],[0,12497,0],[0,10009,0],[0,10003,0],[8,17242,0],[170,14152,0],[0,13496,0],[4,10947,4],[0,9413,0]],
[[0,15437,0],[138,11680,0],[0,12695,0],[0,10517,0],[0,10473,0],[8,18333,0],[174,15238,0],[0,14540,0],[4,11567,0],[4,10246,0]],
[[0,15437,0],[138,11705,0],[0,12746,0],[0,10951,0],[0,11135,0],[8,18981,0],[190,16808,0],[0,15124,0],[4,12468,0],[4,10246,0]],
[[0,16314,0],[138,11871,0],[0,13178,0],[0,12071,0],[0,11649,0],[8,19628,0],[202,17717,0],[0,15448,0],[4,13273,0],[4,10686,0]],
[[0,17533,0],[142,12182,0],[0,13700,0],[3,12782,0],[0,12704,0],[12,19913,0],[210,18197,0],[0,15448,0],[4,13288,0],[4,10686,0]],
[[0,17756,0],[146,12483,4],[0,14007,0],[3,13249,0],[0,13039,0],[12,20389,0],[222,18909,0],[0,16122,0],[4,14246,0],[4,10726,0]],
[[0,18431,0],[154,13200,0],[0,14376,0],[3,13249,0],[0,13080,0],[12,20969,0],[226,19153,0],[0,16383,0],[4,14924,0],[4,10841,0]],
[[0,19047,0],[158,14102,0],[0,15030,0],[3,13779,0],[0,13919,0],[12,22015,0],[226,19646,0],[0,16626,0],[4,15367,0],[4,11296,0]],
[[0,19557,0],[162,15155,0],[0,15361,0],[3,13978,0],[0,14250,0],[12,22015,0],[238,21555,0],[0,17072,0],[7,15813,0],[4,11482,0]],
[[0,19656,0],[166,15494,0],[0,15773,0],[3,14755,0],[0,14436,0],[12,23474,0],[258,23355,4],[0,17722,0],[7,16724,0],[4,12395,0]],
[[0,19656,0],[168,15621,0],[0,15773,0],[3,14755,0],[0,14436,0],[12,23711,0],[266,23867,4],[0,17798,0],[7,16999,0],[4,12629,0]],
[[0,20910,0],[170,16006,0],[0,16317,0],[3,15473,0],[0,15058,0],[13,24050,0],[270,24059,0],[0,18090,0],[7,17349,0],[4,12690,0]],
[[0,21045,0],[178,17150,0],[0,16470,0],[3,15764,0],[0,15781,0],[16,25310,0],[270,24491,0],[0,18280,0],[7,18178,0],[4,13694,0]],
[[0,21559,0],[178,17504,0],[0,17064,0],[3,16390,0],[0,16297,0],[16,25775,0],[277,26224,0],[0,18802,0],[7,18487,0],[4,14175,0]],
[[0,22306,0],[178,17618,0],[0,17153,0],[4,16892,0],[0,16497,0],[16,26053,0],[290,27092,0],[0,19846,0],[7,18678,0],[4,14448,0]],
[[0,22441,0],[178,18003,0],[0,17246,0],[4,17137,0],[0,16784,0],[16,26373,0],[298,28202,0],[0,20345,0],[11,19484,0],[4,15203,0]],
[[0,23182,0],[178,18003,0],[0,17246,0],[4,17844,0],[0,16784,0],[16,26815,0],[298,28946,0],[0,21264,0],[11,20403,0],[4,16178,0]]
]
const riverKills = kha ? khazix.riverKills : [0, 4, 0, 0, 0, 1, 6, 0, 0, 1]
// Match-V5: enemyJungleMonsterKills, buffsStolen, totalEnemyJungleMinionsKilled (CS).
const invasions = kha ? khazix.invasions : [[0,0,0],[1,1,4],[0,0,0],[0,0,0],[0,0,0],[3,0,6],[33,5,53],[2,0,0],[6,1,7],[0,0,0]]
const openingLevels = kha ? khazix.openingLevels : {"2": [78.399, 122.525, 185.791], "7": [70.069, 120.25, 186.526]}

const camps=markers.slice(30,44).map((marker,i)=>({
  marker, name:['Azul','Azul','Vermelho','Vermelho','Gromp','Lobos','Acuâminas','Krugues','Gromp','Lobos','Acuâminas','Krugues','Rio superior','Rio inferior'][i],
  side:i>=12?0:[0,2,4,5,6,7].includes(i)?100:200,
  spawn:i>=12?175:[4,7,8,11].includes(i)?67:55, cooldown:i<4?300:i>=12?150:135, clears:[]
}))
const estimates=[]
function estimateJungle(anchors){
  const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
  const beamWidth=512
  const routes=routeTracks(anchors,players)
  let plans=[{score:0,ready:camps.map(c=>c.spawn),used:players.map(()=>[0,0,0]),events:[]}]
  for(let i=1;i<frames.length;i++){
    const from=frames[i-1].t, until=frames[i].t
    const groups=[]
    for(const [j,track] of anchors.entries()){
      const [cs,xp,epic]=farm[i][j]
      const [prev,priorXP]=farm[i-1][j]
      const count=Math.floor((cs-epic)/4)-Math.floor(prev/4)
      const gold=frames[i].p[j][2]-frames[i-1].p[j][2]
      if(count<=0 || xp<=priorXP || gold<=0)continue
      const stops=track.filter(p=>p.t>=from && p.t<=until)
      const path=routes[j].filter(p=>p.t>=from && p.t<=until && !p.death)
      const [monsters,buffs,enemyCS]=invasions[j]
      const limits=[Math.max(0,Math.min(monsters,Math.floor(enemyCS/4))-buffs),buffs,riverKills[j]]
      const levels=i<=4 && openingLevels[j+1]
      const options=[]
      // Compare complete sequences between observations, including partial explanations.
      function extend(k,a,events,score,used){
        if(events.length)options.push({events,score,used})
        if(events.length===count)return
        const number=Math.floor(prev/4)+events.length+1
        const level=levels && levels[{1:0,3:1,6:2}[number]]
        for(;k<stops.length;k++,a=stops[k-1]){
          const b=stops[k]
          if(a.death)continue
          for(const [n,camp] of camps.entries()){
            if(events.some(e=>e.n===n))continue
            const invade=camp.side!==0 && camp.side!==players[j].team
            const kind=!camp.side?2:invade?Number(n<4):-1
            if(kind>=0 && used[kind]>=limits[kind])continue
            const walk=dist(a,camp.marker), exit=dist(camp.marker,b)
            const arrival=Math.max(camp.spawn,a.t+walk/390)
            const t=level?Math.max(arrival+2,level):arrival+(i<5?11:5)
            if(t+exit/390>b.t || t>=b.t)continue
            const detour=walk+exit-dist(a,b)
            const near=Math.min(walk,exit)
            const offRoute=path.reduce((d,p)=>Math.min(d,dist(p,camp.marker)),Infinity)
            const pending=levels && number===2 && exit<1350 && levels[1]>=b.t && levels[1]-b.t<4
            const opening=levels && number<=6 && camp.side===players[j].team
            const cost=detour*.65+near*.38+offRoute*.4+walk*.12
            const evidence=kind===1?1600:kind===2?700:kind===0?350:0
            const value=4200+evidence-cost+(opening?1900:0)-(pending?6500:0)
            if(value<=0)continue
            const reason=invade?(n<4?'possível buff roubado':'possível invasão'):level?'nível e posição':near<1350?'perto da rota':'rota compatível'
            const confidence=near<1200 && offRoute<1200 && !epic && !a.estimated && !b.estimated?'Alta':
              value>1300 || opening?'Média':'Baixa'
            const e={j,n,camp,t,ready:t+camp.cooldown,confidence,reason}
            const next=used.slice()
            if(kind>=0)next[kind]++
            extend(k,{...camp.marker,t,estimated:true},[...events,e],score+value,next)
          }
        }
      }
      extend(1,stops[0],[],0,[0,0,0])
      options.sort((a,b)=>b.score-a.score)
      // Shorter routes remain useful when another player takes a contested camp.
      const kept=Array(count+1).fill(0)
      groups.push({j,limits,options:options.filter(o=>++kept[o.events.length]<=24)})
    }
    if(!groups.length)continue
    // Prune only after every player has competed for the same camps in this interval.
    groups.sort((a,b)=>players[a.j].id-players[b.j].id)
    const next=[]
    function combine(index,plan,events,score){
      if(index===groups.length){
        if(next.length===beamWidth && score<=next.at(-1).score)return
        const ready=plan.ready.slice()
        for(const e of events)ready[e.n]=e.ready
        next.push({score,ready,used:plan.used.slice(),events:plan.events.concat(events)})
        next.sort((a,b)=>b.score-a.score)
        if(next.length>beamWidth)next.pop()
        return
      }
      const {j,limits,options}=groups[index]
      const prior=plan.used[j]
      for(const option of options){
        if(option.used.some((v,k)=>prior[k]+v>limits[k]))continue
        if(option.events.some(e=>e.t-1.8<plan.ready[e.n] || events.some(p=>p.n===e.n)))continue
        plan.used[j]=prior.map((v,k)=>v+option.used[k])
        combine(index+1,plan,events.concat(option.events),score+option.score)
      }
      plan.used[j]=prior
      combine(index+1,plan,events,score)
    }
    for(const plan of plans)combine(0,plan,[],plan.score)
    plans=next
  }
  for(const e of plans[0].events){
    estimates.push(e)
    if(e.confidence==='Baixa')continue
    e.camp.clears.push(e)
    const {x,y}=e.camp.marker
    anchors[e.j].push({x,y,t:e.t-1.8,estimated:true},{x,y,t:e.t,estimated:true})
  }
  for(const track of anchors)track.sort((a,b)=>a.t-b.t)
}
