import { createRouter, createWebHashHistory } from 'vue-router'
import TreePage from './pages/TreePage.vue'
import MemberPage from './pages/MemberPage.vue'
import EditPage from './pages/EditPage.vue'
import AlbumsPage from './pages/AlbumsPage.vue'
import GalleryPage from './pages/GalleryPage.vue'

// Der Teil nach # bleibt im Browser. Direktlinks funktionieren auch nach einem Neuladen.
export default createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', redirect: '/stammbaum' },
    { path: '/stammbaum', component: TreePage },
    { path: '/neu', component: EditPage },
    { path: '/person/:id', component: MemberPage },
    { path: '/person/:id/bearbeiten', component: EditPage },
    { path: '/alben', component: AlbumsPage },
    { path: '/alben/:id', component: GalleryPage },
    { path: '/:pathMatch(.*)*', redirect: '/stammbaum' },
  ],
  scrollBehavior: () => ({ top: 0 }),
})
