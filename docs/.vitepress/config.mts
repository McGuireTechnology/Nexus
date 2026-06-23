import { defineConfig } from 'vitepress'

export default defineConfig({
  title: 'Assets Docs',
  description: 'Documentation for assets and related resources.',
  themeConfig: {
    nav: [
      { text: 'Guide', link: '/guide/getting-started' },
      { text: 'Projects', link: '/projects/backend' },
      { text: 'Changelog', link: '/changelog/' },
      { text: 'Sign in', link: 'http://app.localhost/signin' }
    ],
    sidebar: [
      {
        text: 'Guide',
        items: [
          { text: 'Getting Started', link: '/guide/getting-started' }
        ]
      },
      {
        text: 'Projects',
        items: [
          { text: 'Backend', link: '/projects/backend' },
          { text: 'Frontend', link: '/projects/frontend' }
        ]
      },
      {
        text: 'Changelog',
        items: [
          { text: 'Overview', link: '/changelog/' },
          { text: '26.6.2', link: '/changelog/26.6.2' },
          { text: '26.6.1', link: '/changelog/26.6.1' },
          { text: '26.6.0', link: '/changelog/26.6.0' }
        ]
      }
    ],
    socialLinks: []
  }
})
