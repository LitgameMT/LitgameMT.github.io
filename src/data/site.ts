export interface CourseMeta {
  slug: string;
  name: string;
  shortDesc: string;
  teacher: string;
  accent: string;
  order: number;
}

export const SITE = {
  title: '白玖 · 笔记与博客',
  author: '白玖',
  tagline: '工科学习记录 · 课程笔记库 · 随笔与技术折腾',
  description: '记录专业课程笔记、数学推导、数值模拟与个人技术探索。支持公式渲染、独立交互式讲义与全站检索。',
  githubUrl: 'https://github.com/LitgameMT/LitgameMT.github.io',
};

// 配置 Giscus 后填入对应值即可启用评论区
export const GISCUS_CONFIG = {
  repo: 'LitgameMT/LitgameMT.github.io',
  repoId: 'R_kgDOWPMXAg',
  category: 'Announcements',
  categoryId: 'DIC_kwDOWPMXAs4DNMyQ',
  mapping: 'pathname',
  lang: 'zh-CN',
};

export const COURSES: CourseMeta[] = [
  {
    slug: 'elastoplasticity',
    name: '弹塑性力学',
    shortDesc: '应力应变、本构关系、莫尔-库伦准则与岩土塑性理论',
    teacher: '张婷',
    accent: '#0f766e',
    order: 1,
  },
  {
    slug: 'numerical-analysis',
    name: '数值分析',
    shortDesc: '误差理论、插值逼近、三次样条与知识大赏交互讲义',
    teacher: '洪倩颖',
    accent: '#2563eb',
    order: 2,
  },
  {
    slug: 'geohazards',
    name: '地质灾害与防治',
    shortDesc: '岩爆前兆与发生时间预测、真三轴实验与科研方法论',
    teacher: '张健智',
    accent: '#b45309',
    order: 3,
  },
  {
    slug: 'mining-frontier',
    name: '采矿前沿',
    shortDesc: '智能采矿、爆破分采、矿热协同、深海深部建井与膏体充填',
    teacher: '胡建华 / 喻智 等',
    accent: '#7c3aed',
    order: 4,
  },
  {
    slug: 'xinzhongte',
    name: '新中特',
    shortDesc: '新时代中国特色社会主义理论与实践课程专题整理',
    teacher: '思政专题',
    accent: '#dc2626',
    order: 5,
  },
];

export function withBase(path: string): string {
  const base = import.meta.env.BASE_URL || '/';
  const cleanBase = base.endsWith('/') ? base : base + '/';
  const cleanPath = path.startsWith('/') ? path.slice(1) : path;
  return cleanBase + cleanPath;
}
