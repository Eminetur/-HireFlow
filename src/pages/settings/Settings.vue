<template>
  <div class="flex flex-col gap-6">
    <div>
      <h1 class="page-title">Ayarlar</h1>
      <p class="text-sm text-gray-500 dark:text-gray-400">
        HireFlow çalışma alanı tercihlerini buradan yönetebilirsin.
      </p>
    </div>

    <section class="flex flex-col gap-4 rounded-lg bg-backgroundSecondary p-5">
      <div>
        <h3 class="text-lg font-semibold">Görünüm</h3>
        <p class="mt-1 text-sm text-gray-500">Uygulamanın temasını düzenle.</p>
      </div>
      <ThemeSwitcher />
    </section>

    <section class="flex flex-col gap-4 rounded-lg bg-backgroundSecondary p-5">
      <div>
        <h3 class="text-lg font-semibold">Genel tercihler</h3>
        <p class="mt-1 text-sm text-gray-500">Dil tercihlerini yönet.</p>
      </div>
      <LanguageSwitcher />
    </section>

    <section class="flex flex-col gap-4 rounded-lg bg-backgroundSecondary p-5">
      <div>
        <h3 class="text-lg font-semibold">Bildirimler</h3>
        <p class="text-sm text-gray-500">
          Bildirim tercihlerini görüntüle ve düzenle.
        </p>
      </div>
      <Notifications />
    </section>
  </div>
</template>

<script setup lang="ts">
import LanguageSwitcher from './language-switcher/LanguageSwitcher.vue'
import ThemeSwitcher from './theme-switcher/ThemeSwitcher.vue'
import Notifications from './notifications/Notifications.vue'
</script>
