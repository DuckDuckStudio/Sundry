import { defineConfig } from "vitepress";
import {
  groupIconMdPlugin,
  groupIconVitePlugin,
} from "vitepress-plugin-group-icons";
import {
  markdown as zhCnMarkdown,
  themeConfigTranslations as zhCnThemeConfigTranslations,
} from "../zh-CN/config.ts";

// https://vitepress.dev/reference/site-config
export default defineConfig({
  title: "Sundry 文档",

  rewrites: {
    "zh-CN/:rest*": ":rest*",
  },

  lastUpdated: true,
  cleanUrls: false,
  base: "/Sundry/",
  head: [["link", { rel: "icon", href: "/Sundry/favicon.ico" }]],

  sitemap: {
    hostname: "https://duckduckstudio.github.io/Sundry/",
  },

  themeConfig: {
    ...zhCnThemeConfigTranslations,

    outline: {
      level: "deep",
    },

    socialLinks: [
      { icon: "github", link: "https://github.com/DuckDuckStudio/Sundry/" },
      { icon: "bilibili", link: "https://space.bilibili.com/2054654702" },
    ],

    search: {
      provider: "local",
      ...zhCnThemeConfigTranslations.search,
    },
  },

  locales: {
    root: { label: "简体中文", markdown: zhCnMarkdown },
  },

  markdown: {
    config(md) {
      md.use(groupIconMdPlugin);
    },
    languageAlias: {
      conf: "ini",
      gitignore: "git-commit",
    },
    theme: {
      light: "catppuccin-latte",
      dark: "catppuccin-mocha",
    },
  },

  vite: {
    plugins: [groupIconVitePlugin()],
  },
});
