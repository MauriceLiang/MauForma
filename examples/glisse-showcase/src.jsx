import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Button,
  Checkbox,
  Combobox,
  ContextMenu,
  Dialog,
  Glass,
  Input,
  Menu,
  Modal,
  Progress,
  RadioGroup,
  ScrollArea,
  SearchField,
  SegmentedControl,
  Select,
  Sheet,
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarInset,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarProvider,
  SidebarSeparator,
  SidebarTrigger,
  Slider,
  Spinner,
  Stepper,
  Switch,
  TabBar,
  Toolbar,
  ToolbarTitle,
} from "glisse";
import "./style.css";
import OpticalCalibration from "./OpticalCalibration.jsx";

const glyphPaths = {
  plus: "M9 3.5v11M3.5 9h11",
  back: "M11 4 6 9l5 5",
  forward: "m7 4 5 5-5 5",
  home: "M2.5 9 9 3.5 15.5 9v6.5h-4v-4h-5v4h-4z",
  search: "M11.5 11.5 15 15M13 7.5a5.5 5.5 0 1 1-11 0 5.5 5.5 0 0 1 11 0Z",
  inbox: "M2.5 4.5h13v9h-4l-1.5 2h-2l-1.5-2h-4zM2.5 9h3l1.5 2h4L12.5 9h3",
  star: "m9 2 2 4.2 4.6.7-3.3 3.2.8 4.6L9 12.5l-4.1 2.2.8-4.6L2.4 6.9 7 6.2z",
  archive: "M2.5 3.5h13v3h-13zM4 6.5v8h10v-8M6.5 9.5h4.5",
  grid: "M2.5 2.5h5v5h-5zM10.5 2.5h5v5h-5zM2.5 10.5h5v5h-5zM10.5 10.5h5v5h-5z",
  list: "M6 4h9M6 9h9M6 14h9M2.5 4h.1M2.5 9h.1M2.5 14h.1",
  trash: "M3 4.5h12M6 4.5v-2h6v2M5 6.5l.7 8h4.6l.7-8",
};

function Glyph({ name, className = "" }) {
  return (
    <svg className={className} viewBox="0 0 18 18" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d={glyphPaths[name] || glyphPaths.plus} />
    </svg>
  );
}

function Section({ id, number, title, description, children }) {
  return (
    <section className="research-section" id={id}>
      <div className="section-heading">
        <span className="section-number">{number}</span>
        <div>
          <h2>{title}</h2>
          <p>{description}</p>
        </div>
      </div>
      {children}
    </section>
  );
}

function ComponentCard({ number, title, description, className = "", children }) {
  return (
    <article className={"component-card " + className} id={"component-" + number}>
      <div className="component-heading">
        <div className="component-title">
          <span className="component-number">{number}</span>
          <h3>{title}</h3>
        </div>
        <span className="version-tag">GLISSE</span>
      </div>
      <p className="component-description">{description}</p>
      <div className="component-demo">{children}</div>
    </article>
  );
}

const rangeItems = [
  { value: "day", label: "日" },
  { value: "week", label: "周" },
  { value: "month", label: "月" },
];
const tabItems = [
  { value: "home", label: "首页", icon: <Glyph name="home" /> },
  { value: "search", label: "搜索", icon: <Glyph name="search" /> },
  { value: "library", label: "资料库", icon: <Glyph name="archive" /> },
];
const appearanceItems = [
  { value: "auto", label: "自动" },
  { value: "light", label: "浅色" },
  { value: "dark", label: "深色" },
];
const cities = [
  "Amsterdam", "Berlin", "Copenhagen", "Dublin", "Helsinki",
  "Lisbon", "London", "Madrid", "Oslo", "Paris", "Prague",
  "Rome", "Stockholm", "Vienna", "Zurich",
];
const notes = [
  "玻璃栏会折射从下方滚过的内容。",
  "内容经过玻璃栏下方时会失焦，并淡出一半以上。",
  "内容滚过后，栏脚会显现一条分界线。",
  "滚动区域从玻璃栏下方开始，因此无需一并柔化。",
];

function App() {
  const [theme, setTheme] = useState("light");
  const [wifi, setWifi] = useState(true);
  const [volume, setVolume] = useState(40);
  const [range, setRange] = useState("week");
  const [tab, setTab] = useState("home");
  const [name, setName] = useState("");
  const [search, setSearch] = useState("");
  const [city, setCity] = useState("Lisbon");
  const [appearance, setAppearance] = useState("auto");
  const [copies, setCopies] = useState(3);
  const [projectName, setProjectName] = useState("");
  const [projectOpen, setProjectOpen] = useState(false);
  const [shareOpen, setShareOpen] = useState(false);
  const [deleteOpen, setDeleteOpen] = useState(false);
  const [comments, setComments] = useState(true);
  const [view, setView] = useState("grid");
  const [noteCount, setNoteCount] = useState(24);
  const [mailbox, setMailbox] = useState("inbox");
  const [libraryQuery, setLibraryQuery] = useState("");
  const [notice, setNotice] = useState("交互示例仅在本地运行，不发送网络请求。");

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    document.documentElement.style.colorScheme = theme;
  }, [theme]);

  const tell = (message) => setNotice(message);
  const mailboxLabel = {inbox:"收件箱",starred:"已加星标",archive:"归档"}[mailbox];
  const mailboxCount = {inbox:24,starred:3,archive:12}[mailbox];
  const photos = Array.from({length:4},(_,i)=>"照片 0"+(i+1)).filter(label=>label.includes(libraryQuery.trim()));

  return (
    <main className="research-page">
      <Glass className="page-hero" variant="regular">
        <div className="hero-copy">
          <p className="eyebrow">GLISSE / COMPONENT STUDY</p>
          <h1>液态玻璃<br /><span>组件研究</span></h1>
          <p className="hero-summary">基于 Glisse 官方示例的组件目录，所有样例均可交互。</p>
        </div>
        <div className="hero-actions">
          <span className="component-count">23 个组件 <i /> 4 个分类</span>
          <Button onClick={() => setTheme((value) => value === "light" ? "dark" : "light")}>
            {theme === "light" ? "深色外观" : "浅色外观"}
          </Button>
        </div>
        <div className="hero-mark" aria-hidden="true">G.</div>
      </Glass>

      <nav className="section-index" aria-label="Research sections">
        <a href="#material"><span>01</span> 材质</a>
        <a href="#controls"><span>02</span> 控件与输入</a>
        <a href="#overlays"><span>03</span> 菜单与浮层</a>
        <a href="#navigation"><span>04</span> 导航与滚动</a>
      </nav>

      <Section
        id="material"
        number="01"
        title="材质"
        description="先观察玻璃本身：常规、清透，以及控件使用的默认材质。"
      >
        <div className="component-grid">
          <ComponentCard number="01" title="Glass · 玻璃材质" description="每个表面都可以调整形状；下方对比三种材质外观。" className="wide-card">
            <OpticalCalibration />
            <div className="glass-examples">
              <Glass variant="regular" interactive className="glass-swatch">
                <strong>Regular</strong>
                <span>常规</span>
              </Glass>
              <Glass variant="clear" interactive className="glass-swatch">
                <strong>Clear</strong>
                <span>清透</span>
              </Glass>
              <Glass interactive className="glass-swatch">
                <strong>Default</strong>
                <span>默认</span>
              </Glass>
            </div>
          </ComponentCard>
        </div>
      </Section>

      <Section
        id="controls"
        number="02"
        title="控件与输入"
        description="选择、数值、文本输入与状态反馈。样例保留组件自身的交互方式。"
      >
        <div className="component-grid">
          <ComponentCard number="02" title="Button · 按钮" description="玻璃、填充、危险操作和自定义色调按钮。">
            <div className="button-row">
              <Button onClick={() => tell("已点击取消按钮。")}>取消</Button>
              <Button variant="filled" onClick={() => tell("已点击继续按钮。")}>继续</Button>
              <Button destructive onClick={() => tell("已点击删除按钮。")}>删除</Button>
              <Button tint="#ff9500" variant="filled" onClick={() => tell("已设置提醒。")}>提醒我</Button>
            </div>
          </ComponentCard>

          <ComponentCard number="03" title="Switch · 开关" description="受控的开关值；状态通过 Glisse 回调更新。">
            <div className="control-row">
              <div><strong>无线网络</strong><span>{wifi ? "已连接" : "未连接"}</span></div>
              <Switch aria-label="Wi-Fi" checked={wifi} onCheckedChange={setWifi} />
            </div>
          </ComponentCard>

          <ComponentCard number="04" title="Slider · 滑块" description="拖动滑块或使用键盘调整数值。">
            <div className="stack">
              <div className="control-row"><label htmlFor="volume-slider">音量</label><output>{volume}</output></div>
              <Slider id="volume-slider" aria-label="Volume" value={volume} onValueChange={setVolume} style={{ width: "100%" }} />
            </div>
          </ComponentCard>

          <ComponentCard number="05" title="Segmented Control · 分段选择" description="在同一条轨道上选择一个选项；玻璃透镜会跟随按压或拖动。">
            <SegmentedControl aria-label="时间范围" items={rangeItems} value={range} onValueChange={setRange} style={{ width: "100%" }} />
          </ComponentCard>

          <ComponentCard number="06" title="Tab Bar · 标签栏" description="切换标签时，选中状态会在共享的玻璃轨道上移动。">
            <div className="stack">
              <TabBar aria-label="资料库分区" items={tabItems} value={tab} onValueChange={setTab} style={{ width: "100%" }} />
              <p className="selection-readout">当前选择：{tabItems.find((item) => item.value === tab)?.label}</p>
            </div>
          </ComponentCard>

          <ComponentCard number="07" title="Input · 输入框" description="受控文本输入框，通过 onValueChange 返回输入内容。">
            <Input aria-label="Name" placeholder="Name" value={name} onValueChange={setName} style={{ width: "100%" }} />
          </ComponentCard>

          <ComponentCard number="08" title="Search Field · 搜索框" description="带放大镜图标和清空按钮的搜索输入框。">
            <SearchField aria-label="Search" placeholder="Search" value={search} onValueChange={setSearch} style={{ width: "100%" }} />
          </ComponentCard>

          <ComponentCard number="09" title="Checkbox · 复选框" description="展示选中、未选中和部分选中状态。">
            <div className="check-list">
              <label><Checkbox defaultChecked /> <span>显示隐藏文件</span></label>
              <label><Checkbox /> <span>文件夹置顶</span></label>
              <label><Checkbox indeterminate /> <span>同步所有相簿</span></label>
            </div>
          </ComponentCard>

          <ComponentCard number="10" title="Combobox · 可搜索选择框" description="输入关键词筛选选项；列表中包含一个不可用选项。">
            <Combobox
              aria-label="城市"
              placeholder="选择城市"
              items={cities.map((value) => ({ value, disabled: value === "Oslo" }))}
              value={city}
              onValueChange={setCity}
              style={{ width: "100%" }}
            />
          </ComponentCard>

          <ComponentCard number="11" title="Radio Group · 单选组" description="从多个选项中选择一个，也可以用键盘方向键切换。">
            <RadioGroup aria-label="单选外观示例" defaultValue="auto" items={appearanceItems} className="radio-example" />
          </ComponentCard>

          <ComponentCard number="12" title="Stepper · 步进器" description="使用加减按钮按整数步长调整数值。">
            <div className="control-row stepper-row">
              <span>份数 <b>{copies}</b></span>
              <Stepper aria-label="份数" value={copies} onValueChange={setCopies} min={1} max={10} />
            </div>
          </ComponentCard>

          <ComponentCard number="13" title="Select · 下拉选择" description="原生 select 控件位于玻璃表面中；移动端会使用系统选择菜单。">
            <Select aria-label="下拉外观示例" value={appearance} onValueChange={setAppearance} items={appearanceItems} style={{ width: "100%" }} />
          </ComponentCard>

          <ComponentCard number="14" title="Progress · 进度条" description="同时展示确定进度与等待进度两种状态。">
            <div className="progress-examples">
              <Progress aria-label="Uploading" value={0.4} />
              <Progress aria-label="Connecting" />
            </div>
          </ComponentCard>

          <ComponentCard number="15" title="Spinner · 加载指示器" description="三种尺寸的加载状态指示器。">
            <div className="spinner-row">
              <Spinner size="sm" aria-label="Loading small" />
              <Spinner aria-label="Loading" />
              <Spinner size="lg" aria-label="Loading large" />
            </div>
          </ComponentCard>
        </div>
      </Section>

      <Section
        id="overlays"
        number="03"
        title="菜单与浮层"
        description="从触发按钮、控件或指针所在区域打开的浮动玻璃界面。"
      >
        <div className="component-grid">
          <ComponentCard number="16" title="Menu · 菜单" description="包含分隔线和危险操作的快捷菜单。">
            <Menu
              aria-label="More"
              align="end"
              items={[
                { label: "重命名", onSelect: () => tell("已选择重命名。") },
                { label: "复制一份", onSelect: () => tell("已选择复制。") },
                "separator",
                { label: "删除", destructive: true, onSelect: () => tell("已选择删除。") },
              ]}
            />
          </ComponentCard>

          <ComponentCard number="17" title="Context Menu · 上下文菜单" description="右键单击或长按示例区域，即可打开菜单。">
            <ContextMenu
              aria-label="照片"
              className="context-surface"
              items={[
                { label: "打开", onSelect: () => tell("已选择打开。") },
                { label: "查看信息", onSelect: () => tell("已选择查看信息。") },
                { label: "重命名", onSelect: () => tell("已选择重命名。") },
                "separator",
                { label: "复制一份", onSelect: () => tell("已选择复制一份。") },
                { label: "共享…", disabled: true },
                "separator",
                { label: "移到废纸篓", destructive: true, onSelect: () => setDeleteOpen(true) },
              ]}
            >
              <span>右键点击这张照片</span>
              <span className="context-photo">现场记录 / 07</span>
            </ContextMenu>
          </ComponentCard>

          <ComponentCard number="18" title="Sheet · 抽屉面板" description="受控开关状态的分享面板；可以拖动、关闭或操作内部控件。">
            <Button onClick={() => setShareOpen(true)}>打开面板</Button>
          </ComponentCard>

          <ComponentCard number="19" title="Dialog · 对话框" description="删除记录前显示确认信息，并阻止背景页面操作。">
            <Button destructive onClick={() => setDeleteOpen(true)}>删除记录…</Button>
          </ComponentCard>

          <ComponentCard number="20" title="Modal · 模态窗口" description="带标题栏、表单内容和底部操作按钮的窗口。">
            <Button onClick={() => {setProjectName("");setProjectOpen(true)}}>新建项目…</Button>
          </ComponentCard>
        </div>
      </Section>

      <Section
        id="navigation"
        number="04"
        title="导航与滚动"
        description="侧边栏、工具栏，以及内容从顶部玻璃栏下方滚过的滚动区域。"
      >
        <div className="component-grid">
          <ComponentCard number="21" title="Sidebar · 侧边栏" description="由官方提供的侧边栏部件组合成的玻璃导航栏。" className="wide-card">
            <SidebarProvider className="sidebar-demo" shortcut={false} breakpoint={600}>
              <Sidebar aria-label="Mail" value={mailbox} onValueChange={setMailbox} collapsible="icon" style={{ "--lg-sidebar-width": "216px" }}>
                <SidebarHeader>
                  <div className="sidebar-brand"><span>邮件</span><SidebarTrigger aria-label="切换侧边栏" /></div>
                </SidebarHeader>
                <SidebarContent>
                  <SidebarGroup>
                    <SidebarGroupLabel>邮箱</SidebarGroupLabel>
                    <SidebarGroupContent>
                      <SidebarMenu>
                        <SidebarMenuItem><SidebarMenuButton value="inbox"><Glyph name="inbox" /><span>收件箱</span></SidebarMenuButton></SidebarMenuItem>
                        <SidebarMenuItem><SidebarMenuButton value="starred"><Glyph name="star" /><span>已加星标</span></SidebarMenuButton></SidebarMenuItem>
                        <SidebarMenuItem><SidebarMenuButton value="archive"><Glyph name="archive" /><span>归档</span></SidebarMenuButton></SidebarMenuItem>
                      </SidebarMenu>
                    </SidebarGroupContent>
                  </SidebarGroup>
                </SidebarContent>
                <SidebarSeparator />
                <SidebarFooter><span className="sidebar-account">本地研究账户</span></SidebarFooter>
              </Sidebar>
              <SidebarInset className="sidebar-inset-demo">
                <Toolbar aria-label="邮件工具栏" items={[<ToolbarTitle title={mailboxLabel} subtitle={mailboxCount+" 封邮件"} />, "spacer", [{ label: "写邮件", icon: <Glyph name="plus" />, onSelect: () => tell("已选择写邮件。") }]]} />
                <div className="sidebar-message"><span>{mailboxLabel} / {mailboxCount}</span><strong>所有组件都在这里。</strong><p>选择侧边栏中的项目，观察选中状态如何变化。</p></div>
              </SidebarInset>
            </SidebarProvider>
          </ComponentCard>

          <ComponentCard number="22" title="Toolbar · 工具栏" description="将操作分组、标题、搜索框和弹性间距放进同一条工具栏。" className="wide-card">
            <div className="toolbar-frame">
              <Toolbar
                aria-label="资料库"
                items={[
                  [{ label: "后退", icon: <Glyph name="back" />, onSelect: () => tell("已选择后退。") }, { label: "前进", icon: <Glyph name="forward" />, disabled: true }],
                  <ToolbarTitle title="资料库" subtitle={photos.length+" 个项目"} />,
                  "spacer",
                  <SearchField aria-label="搜索资料库" placeholder="搜索" value={libraryQuery} onValueChange={setLibraryQuery} style={{ width: 180 }} />,
                  [{ label: "网格", icon: <Glyph name="grid" />, pressed: view === "grid", onSelect: () => setView("grid") }, { label: "列表", icon: <Glyph name="list" />, pressed: view === "list", onSelect: () => setView("list") }],
                ]}
              />
              <div className="toolbar-library">
                {photos.length===0 && <p className="selection-readout">没有匹配的照片</p>}
                {photos.map(label => <span key={label} className={view === "grid" ? "library-tile" : "library-row"}>{view === "grid" ? label : label + " — 现场记录"}</span>)}
              </div>
            </div>
          </ComponentCard>

          <ComponentCard number="23" title="Scroll Area · 滚动区域" description="内容从顶部玻璃栏下方开始，并在滚过栏后逐渐模糊、淡出。">
            <div className="scroll-frame">
              <Toolbar
                aria-label="记录"
                className="scroll-toolbar"
                style={{ position: "absolute", inset: "0 0 auto", zIndex: 1, padding: "12px 12px 8px" }}
                items={[
                  <ToolbarTitle title="记录" subtitle={noteCount + " 条记录"} />,
                  "spacer",
                  [{ label: "新建记录", icon: <Glyph name="plus" />, onSelect: () => setNoteCount((count) => count + 1) }],
                ]}
              />
              <ScrollArea bar={56}>
                <div className="scroll-notes">
                  {Array.from({ length: noteCount }, (_, index) => (
                    <p key={index}>
                      <strong>记录 {index + 1}</strong>
                      <span>{notes[index % notes.length]}</span>
                    </p>
                  ))}
                </div>
              </ScrollArea>
            </div>
          </ComponentCard>
        </div>
      </Section>

      <p className="live-notice" role="status" aria-live="polite">{notice}</p>
      <footer className="page-footer">
        <span>Glisse · 液态玻璃组件研究</span>
        <span>本地交互样例 · Glisse MIT · Kelvin Zhang</span>
      </footer>

      <Sheet aria-label="Share" open={shareOpen} onOpenChange={setShareOpen}>
        <h3 className="overlay-title">共享相簿</h3>
        <p className="overlay-copy">本地分享控件演示，不会创建公开链接。</p>
        <label className="overlay-switch">允许评论 <Switch aria-label="允许评论" checked={comments} onCheckedChange={setComments} /></label>
        <div className="overlay-actions">
          <Button onClick={() => setShareOpen(false)}>取消</Button>
          <Button variant="filled" onClick={() => { setShareOpen(false); tell("已触发本地复制示例（未写入剪贴板）。"); }}>模拟复制链接</Button>
        </div>
      </Sheet>

      <Dialog
        open={deleteOpen}
        onOpenChange={setDeleteOpen}
        title="删除“记录”？"
        description="这是确认交互示例，不会删除真实记录。"
        actions={<><Button onClick={() => setDeleteOpen(false)}>取消</Button><Button destructive onClick={() => { setDeleteOpen(false); tell("已确认本地删除示例（未删除真实记录）。"); }}>删除</Button></>}
      />

      <Modal
        open={projectOpen}
        onOpenChange={setProjectOpen}
        title="新建项目"
        footer={<><Button onClick={() => setProjectOpen(false)}>取消</Button><Button variant="filled" disabled={!projectName.trim()} onClick={() => { setProjectOpen(false); tell("已创建本地示例：" + projectName.trim()); }}>创建</Button></>}
      >
        <div className="modal-form">
          <Input aria-label="名称" placeholder="项目名称" value={projectName} onValueChange={setProjectName} />
          <label className="control-row"><span>通知</span><Switch defaultChecked aria-label="通知" /></label>
        </div>
      </Modal>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);
