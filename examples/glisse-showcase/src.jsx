import React,{useState,useEffect} from 'react';
import {createRoot} from 'react-dom/client';
import {Glass,Button,Switch,Slider,SegmentedControl,TabBar,Input,SearchField,Checkbox,RadioGroup,Select,Combobox,Stepper,Progress,Spinner,Menu,ContextMenu,Dialog,Modal,Sheet,Toolbar,ToolbarTitle,ScrollArea} from 'glisse';
import './style.css';
const icon=d=><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={d}/></svg>;
const icons={home:icon('M3 11 12 4l9 7v9h-6v-6H9v6H3z'),search:icon('M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 1 0 0-13m5 11.5 5 5'),library:icon('M4 5h16v14H4zM8 9h8M8 13h8'),plus:icon('M12 5v14M5 12h14')};
const tabs=[{value:'home',label:'概览',icon:icons.home},{value:'search',label:'探索',icon:icons.search},{value:'library',label:'收藏',icon:icons.library}];
const choices=[{value:'a',label:'全部'},{value:'b',label:'近期'},{value:'c',label:'收藏'}];
function App(){
 const [theme,setTheme]=useState('light'),[backdrop,setBackdrop]=useState('terrain'),[variant,setVariant]=useState('clear'),[bend,setBend]=useState(2),[dispersion,setDispersion]=useState(.6),[refraction,setRefraction]=useState(true),[section,setSection]=useState('material'),[active,setActive]=useState('home'),[checked,setChecked]=useState(true),[amount,setAmount]=useState(45),[count,setCount]=useState(3),[query,setQuery]=useState(''),[overlay,setOverlay]=useState(''),[notice,setNotice]=useState(''),[lens,setLens]=useState(false);
 useEffect(()=>{document.documentElement.dataset.theme=theme;document.documentElement.style.colorScheme=theme;document.documentElement.dataset.glisseRefraction=refraction?'on':'off'},[theme,refraction]);
 const tune={'--lg-glass-bend':bend,'--lg-glass-dispersion':dispersion};
 const options=[{value:'material',label:'光学材质'},{value:'controls',label:'组件交互'},{value:'navigation',label:'导航与浮层'}];
 return <main><header><div><h1>Liquid Glass</h1><p>真实光学材质与 Glisse 原版组件研究</p></div><button className="plain" onClick={()=>setTheme(t=>t==='light'?'dark':'light')}>{theme==='light'?'深色模式':'浅色模式'}</button></header>
 <div className="section-nav"><SegmentedControl aria-label="实验分区" items={options} value={section} onValueChange={setSection}/></div>
 {section==='material'?<div className="work"><section className="stage" data-scene={backdrop} aria-label="玻璃材质预览">
 <img data-glisse-backdrop="" className="backdrop" src={'/'+backdrop+'.svg'} alt="" />
 <Glass id="reference-glass" variant={variant} className={'sample '+(lens?'lens':'')} style={{...tune,borderRadius:lens?'50%':32}}>{!lens&&<div className="sample-copy"><span>FIELD NOTES / 07</span><strong>透过材质，看到内容。</strong><p>Observe the bend at the rim.</p></div>}</Glass>
 <div className="stage-toolbar"><Button aria-label="切换透镜" onClick={()=>setLens(!lens)}>{lens?'矩形玻璃':'圆形透镜'}</Button><Button variant="filled" onClick={()=>setBackdrop(b=>b==='terrain'?'calibration':'terrain')}>切换背景</Button></div>
 </section><aside className="controls"><h2>材质比较</h2><p className="muted">直接运行仓库内固定版本 Glisse 光学引擎。实际像素能力须按浏览器验证。</p><label className="row">真实折射 <Switch aria-label="真实折射" checked={refraction} onCheckedChange={setRefraction}/></label>
 <label>材质类型</label><SegmentedControl aria-label="材质类型" items={[{value:'clear',label:'Clear'},{value:'regular',label:'Regular'}]} value={variant} onValueChange={setVariant}/>
 <label className="row" htmlFor="bend">折射强度 <output>{bend.toFixed(1)}</output></label><Slider id="bend" aria-label="折射强度" min={0} max={3} step={.1} value={bend} onValueChange={setBend}/>
 <label className="row" htmlFor="dispersion">色散 <output>{dispersion.toFixed(1)}</output></label><Slider id="dispersion" aria-label="色散" min={0} max={1.5} step={.1} value={dispersion} onValueChange={setDispersion}/>
 <label>背景</label><SegmentedControl aria-label="背景" items={[{value:'terrain',label:'场景'},{value:'calibration',label:'校准网格'}]} value={backdrop} onValueChange={setBackdrop}/>
 <button className="plain" onClick={()=>{setBend(2);setDispersion(.6);setVariant('clear');setLens(false);setRefraction(true)}}>恢复初始值</button>
 </aside></div>:<section className="component-stage" aria-label="组件实验"><img data-glisse-backdrop="" className="backdrop" src="/terrain.svg" alt=""/>
 {section==='controls'?<div className="specimens"><div className="group"><h2>按钮与反馈</h2><div className="flow"><Button onClick={()=>setNotice('已触发普通操作')}>普通按钮</Button><Button variant="filled" onClick={()=>setNotice('已触发主要操作')}>主要操作</Button><Button icon={icons.plus} aria-label="增加" onClick={()=>setCount(c=>Math.min(10,c+1))}/><Button disabled>不可用</Button><Spinner aria-label="加载示意"/></div><Progress aria-label="本地进度" value={amount/100}/></div>
 <div className="group"><h2>输入与选择</h2><Input aria-label="名称" placeholder="输入名称" value={query} onChange={e=>setQuery(e.target.value)}/><SearchField aria-label="搜索" placeholder="搜索内容" value={query} onChange={e=>setQuery(e.target.value)}/><Select aria-label="选择" items={choices} defaultValue="a"/><Combobox aria-label="城市" items={['北京','上海','深圳','杭州'].map(value=>({value}))} defaultValue="北京"/><RadioGroup aria-label="分类" items={choices} defaultValue="a"/><label className="row">启用选项 <Checkbox defaultChecked/></label></div>
 <div className="group"><h2>精细交互</h2><label className="row">开关 <Switch aria-label="示例开关" checked={checked} onCheckedChange={setChecked}/></label><SegmentedControl aria-label="分段控制" items={choices} defaultValue="a"/><Slider aria-label="音量" min={0} max={100} value={amount} onValueChange={setAmount}/><div className="row">数量：{count}<Stepper aria-label="数量" value={count} onValueChange={setCount} min={1} max={10}/></div></div></div>:
 <div className="specimens"><div className="group"><h2>导航</h2><TabBar aria-label="导航示例" items={tabs} value={active} onValueChange={setActive}/><Toolbar aria-label="工具栏示例" items={[[{label:'增加',icon:icons.plus,onSelect:()=>setCount(c=>Math.min(10,c+1))}],<ToolbarTitle title="收藏" subtitle={count+' 个对象'}/>,'spacer']}/><p>当前：{tabs.find(t=>t.value===active)?.label}</p></div><div className="group"><h2>浮层与菜单</h2><div className="flow"><Button onClick={()=>setOverlay('dialog')}>对话框</Button><Button onClick={()=>setOverlay('modal')}>模态面板</Button><Button onClick={()=>setOverlay('sheet')}>底部面板</Button><Menu aria-label="更多操作" items={[{label:'收藏',onSelect:()=>setNotice('已收藏示例')},{label:'查看信息',onSelect:()=>setOverlay('modal')},'separator',{label:'删除',destructive:true,onSelect:()=>setOverlay('dialog')}]}/></div><ContextMenu aria-label="上下文菜单" items={[{label:'查看详情',onSelect:()=>setOverlay('modal')}]}>在此右键查看上下文菜单</ContextMenu></div><div className="group scroll-demo"><h2>滚动内容</h2><ScrollArea><div>{Array.from({length:12},(_,i)=><p key={i}>本地记录 {i+1} — 滚动观察材质</p>)}</div></ScrollArea></div></div>}
 </section>}
 <p role="status" className="notice">{notice||'本地研究示例，无远程业务请求。'}</p>
 <Dialog open={overlay==='dialog'} onOpenChange={o=>setOverlay(o?'dialog':'')} title="移除本地示例？" description="仅更新本地实验状态。" actions={<><Button onClick={()=>setOverlay('')}>取消</Button><Button destructive onClick={()=>{setNotice('已确认移除示例');setOverlay('')}}>确认</Button></>}/>
 <Modal open={overlay==='modal'} onOpenChange={o=>setOverlay(o?'modal':'')} title="组件详情"><p>真实 Glisse 模态面板，按 Escape 关闭。</p><Button onClick={()=>setOverlay('')}>完成</Button></Modal>
 <Sheet aria-label="底部面板" open={overlay==='sheet'} onOpenChange={o=>setOverlay(o?'sheet':'')}><h2>本地示例面板</h2><p>拖动或关闭观察真实组件行为。</p><Button onClick={()=>setOverlay('')}>完成</Button></Sheet>
 <footer>Glisse v1.0.2 · MIT · Kelvin Zhang · 本地固定源码 · 不代表 Apple 官方实现。</footer></main>
}
createRoot(document.getElementById('root')).render(<App/>);
