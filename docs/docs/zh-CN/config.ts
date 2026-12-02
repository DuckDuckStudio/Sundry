import {
  defineAdditionalConfig,
  type DefaultTheme,
  type MarkdownLocaleOptions,
} from "vitepress";
import { githubLink } from "../.vitepress/constants.ts";

export const markdown: MarkdownLocaleOptions = {
  container: {
    tipLabel: "提示",
    infoLabel: "信息",
    warningLabel: "警告",
    dangerLabel: "危险",
    detailsLabel: "详细信息",
    noteLabel: "注意",
    importantLabel: "重要",
    cautionLabel: "小心",
  },
  codeCopyButton: {
    tooltipText: "复制代码",
    copiedText: "已复制",
  },
};

// https://vitepress.dev/reference/default-theme-search#local-search-i18n
function searchOptions(): Partial<DefaultTheme.LocalSearchOptions> {
  return {
    translations: {
      button: {
        buttonText: "搜索",
        buttonAriaLabel: "搜索",
      },
      modal: {
        displayDetails: "显示详细列表",
        resetButtonTitle: "重置搜索",
        backButtonTitle: "关闭搜索",
        noResultsText: "没有结果",
        footer: {
          selectText: "选择",
          selectKeyAriaLabel: "输入",
          navigateText: "导航",
          navigateUpKeyAriaLabel: "上箭头",
          navigateDownKeyAriaLabel: "下箭头",
          closeText: "关闭",
          closeKeyAriaLabel: "esc",
        },
      },
    },
  };
}

function sidebarConfig(): DefaultTheme.SidebarItem[] {
  return [
    { text: "信息概览", link: "." },
    {
      text: "配置文件版本",
      collapsed: false,
      items: [
        { text: "1.4（最新）", link: "1.4/" },
        { text: "1.3", link: "1.3/" },
        { text: "1.2", link: "1.2/" },
        { text: "1.1", link: "1.1/" },
        { text: "1.0", link: "1.0/" },
        { text: "0.3", link: "0.3/" },
        { text: "0.2", link: "0.2/" },
        { text: "0.1 (old)", link: "0.1/" },
      ],
    },
  ];
}

function sidebarGuide(): DefaultTheme.SidebarItem[] {
  return [
    {
      text: "准备工作",
      collapsed: false,
      items: [
        { text: "安装", link: "installation" },
        { text: "初始配置", link: "initialization" },
        { text: "下一步", link: "next_step" },
      ]
    }
  ]
}

function sidebarCommand(): DefaultTheme.SidebarItem[] {
  return [
    {
      text: "可用命令",
      collapsed: false,
      items: [
        { text: "autoremove", link: "autoremove" },
        { text: "cat", link: "cat" },
        { text: "cleanup", link: "cleanup" },
        { text: "config", link: "config" },
        { text: "fun", link: "fun" },
        { text: "help", link: "help" },
        { text: "ignore", link: "ignore" },
        { text: "logs-analyse", link: "logs-analyse" },
        { text: "modify", link: "modify" },
        { text: "prune", link: "prune" },
        { text: "reg", link: "reg" },
        { text: "remove", link: "remove" },
        { text: "repr", link: "repr" },
        { text: "revert", link: "revert" },
        { text: "sync", link: "sync" },
        { text: "ver", link: "ver" },
        { text: "verify", link: "verify" },
      ]
    },
    { text: "各命令在其他系统上的支持情况", link: "support_on_other_systems" }
  ]
}

export const themeConfigTranslations = {
  search: { options: searchOptions() },

  sidebar: {
    "/config/": { base: "/config/", items: sidebarConfig() },
    "/guide/": { base: "/guide/", items: sidebarGuide() },
    "/command/": { base: "/command/", items: sidebarCommand() },
  },

  editLink: {
    pattern: `${githubLink}edit/main/docs/docs/:path`,
    text: "在 GitHub 上编辑此页面",
  },

  footer: {
    message:
      '使用 <a href="https://vitepress.dev/zh/">VitePress</a> + <a href="https://github.com/catppuccin/vitepress">Catppuccin</a> (Latte + Mocha) 主题构建 ❤️',
    copyright: '<a href="https://duckduckstudio.github.io/Sundry/">Sundry 文档</a> © 2025 by <a href="https://github.com/DuckDuckStudio/">鸭鸭「カモ」</a> 基于 <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> 许可证许可。',
  },

  docFooter: {
    prev: "上一页",
    next: "下一页",
  },

  outline: {
    label: "页面导航",
  },

  lastUpdated: {
    text: "最后更新于",
  },

  notFound: {
    title: "页面未找到",
    quote: "这里没有你想要的东西。",
    linkLabel: "前往首页",
    linkText: "带我回首页",
  },

  langMenuLabel: "多语言",
  returnToTopLabel: "回到顶部",
  sidebarMenuLabel: "菜单",
  darkModeSwitchLabel: "主题",
  lightModeSwitchTitle: "切换到浅色模式",
  darkModeSwitchTitle: "切换到深色模式",
  skipToContentLabel: "跳转到内容",
};

export default defineAdditionalConfig({
  lang: "zh-Hans",
  themeConfig: {
    ...themeConfigTranslations,

    nav: [
      {
        text: "可用命令",
        link: "/command/help",
      },
      {
        text: "配置文档",
        link: "/config/",
      },
      {
        text: "指南",
        link: "/guide/installation",
      },
    ],
  },
});
