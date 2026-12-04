import React, {useState} from "react";
import {Glass, Button, Switch, Slider, SegmentedControl} from "glisse";

// This isolated scene uses the actual marked-media optical renderer.
// Keep it separate from the component specimens and the ordinary page chrome.
const variants=[{value:"regular",label:"Regular"},{value:"clear",label:"Clear"},{value:"default",label:"Default"}];
const scenes=[{value:"calibration",label:"校准网格"},{value:"terrain",label:"场景"}];
export default function OpticalCalibration(){
  const [scene,setScene]=useState("calibration");
  const [variant,setVariant]=useState("clear");
  const [enabled,setEnabled]=useState(true);
  const [circle,setCircle]=useState(false);
  const [bend,setBend]=useState(1);
  const [dispersion,setDispersion]=useState(.6);
  return <div className="optical-research" aria-label="真实光学校准">
    <div className="optical-stage" data-scene={scene} data-glisse-refraction={enabled?"on":"off"}>
      <img className="optical-backdrop" data-glisse-backdrop="" src={"/"+scene+".svg"} alt="" />
      <Glass id="reference-glass" aria-hidden="true" variant={variant==="default"?undefined:variant}
        className={"optical-sample"+(circle?" is-circle":"")}
        style={{borderRadius:circle?"50%":30,"--lg-glass-bend":bend,"--lg-glass-dispersion":dispersion}} />
    </div>
    <div className="optical-controls">
      <h3>真实光学校准</h3>
      <p>在同一背景、同一位置观察边缘折射与透明度。此处使用 Glisse 原版光学引擎，不使用模拟塑料材质。</p>
      <label className="control-row">真实折射 <Switch aria-label="真实折射" checked={enabled} onCheckedChange={setEnabled}/></label>
      <SegmentedControl aria-label="光学背景" items={scenes} value={scene} onValueChange={setScene} />
      <SegmentedControl aria-label="光学材质" items={variants} value={variant} onValueChange={setVariant} />
      <div className="stack"><div className="control-row"><label htmlFor="optical-bend">折射强度</label><output>{bend.toFixed(1)}</output></div><Slider id="optical-bend" min={0} max={3} step={.1} value={bend} onValueChange={setBend}/></div>
      <div className="stack"><div className="control-row"><label htmlFor="optical-dispersion">色散</label><output>{dispersion.toFixed(1)}</output></div><Slider id="optical-dispersion" min={0} max={1.5} step={.1} value={dispersion} onValueChange={setDispersion}/></div>
      <div className="button-row"><Button onClick={()=>setCircle(v=>!v)}>{circle?"圆角矩形":"圆形透镜"}</Button><Button onClick={()=>{setScene("calibration");setVariant("clear");setEnabled(true);setCircle(false);setBend(1);setDispersion(.6)}}>恢复默认</Button></div>
      <p>开关仅表示请求折射；实际渲染路径与质量需在当前浏览器实测。</p>
    </div>
  </div>;
}
