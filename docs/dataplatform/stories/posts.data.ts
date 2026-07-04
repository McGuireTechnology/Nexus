export type StoryPost = {
  title: string
  url: string
  date: string
  summary: string
  tags: string[]
  cover?: string
  author: string
}

export const data: StoryPost[] = [
  {
    title: 'The Many Jobs of Data City',
    url: '/dataplatform/stories/many-jobs-of-data-city',
    date: '2026-07-04',
    summary: 'A tour of how trusted data supports dashboards, automation, operations, and real-world decisions across the city.',
    tags: ['data-platform', 'operations', 'analytics'],
    cover: '/dataplatform/stories/many-jobs-of-data-city/0.png',
    author: 'Nexus Data Platform Team',
  },
  {
    title: 'The Day Data City Got Organized',
    url: '/dataplatform/stories/data-city-got-organized',
    date: '2026-07-03',
    summary: 'How Data City connected messy source streams, built trusted storage, and made shared data useful for everyone.',
    tags: ['data-platform', 'storytelling', 'architecture'],
    cover: '/dataplatform/stories/data-city-gets-organized/0.png',
    author: 'Nexus Data Platform Team',
  },
]