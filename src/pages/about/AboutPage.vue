<script setup lang="ts">
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

const features = [
  { icon: 'work', title: 'jobs', text: 'jobsText' },
  { icon: 'groups', title: 'candidates', text: 'candidatesText' },
  { icon: 'event', title: 'interviews', text: 'interviewsText' },
  { icon: 'analytics', title: 'reports', text: 'reportsText' },
  { icon: 'fact_check', title: 'evaluations', text: 'evaluationsText' },
  { icon: 'security', title: 'security', text: 'securityText' },
]
</script>

<template>
  <div class="space-y-6">
    <div>
      <h1 class="page-title">{{ t('aboutPage.title') }}</h1>
      <p class="text-secondary">{{ t('aboutPage.subtitle') }}</p>
    </div>

    <div class="rounded-xl bg-backgroundSecondary p-6">
      <div class="mb-5 flex h-14 w-14 items-center justify-center rounded-xl bg-primary text-2xl font-bold text-white">
        H
      </div>
      <h2 class="text-2xl font-bold">HireFlow</h2>
      <p class="mt-1 text-sm text-secondary">Smart Recruitment & Applicant Tracking System</p>
      <p class="mt-6 leading-7 text-secondary">{{ t('aboutPage.description') }}</p>
    </div>

    <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <div v-for="item in features" :key="item.title" class="rounded-xl bg-backgroundSecondary p-5">
        <VaIcon :name="`mso-${item.icon}`" size="28px" color="primary" />
        <h3 class="mt-3 font-semibold">{{ t(`aboutPage.${item.title}`) }}</h3>
        <p class="mt-2 text-sm text-secondary">{{ t(`aboutPage.${item.text}`) }}</p>
      </div>
    </div>

    <p class="text-sm text-secondary">HireFlow · Portfolio Project · Version 1.0.0</p>
  </div>
</template>
