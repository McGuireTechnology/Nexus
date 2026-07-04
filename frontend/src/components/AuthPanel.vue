<script setup>
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

defineProps({
  authMode: {
    type: String,
    required: true,
  },
  signInForm: {
    type: Object,
    required: true,
  },
  signUpForm: {
    type: Object,
    required: true,
  },
  isLoading: {
    type: Boolean,
    default: false,
  },
})

defineEmits(["update:authMode", "sign-in", "sign-up"])
</script>

<template>
  <Card class="w-full max-w-[420px]">
    <CardContent>
      <Tabs :model-value="authMode" @update:model-value="$emit('update:authMode', $event)">
        <TabsList class="mb-5 grid w-full grid-cols-2">
          <TabsTrigger value="signin">Sign in</TabsTrigger>
          <TabsTrigger value="signup">Sign up</TabsTrigger>
        </TabsList>

        <TabsContent value="signin">
          <form class="flex flex-col gap-4" @submit.prevent="$emit('sign-in')">
            <Label>
              Username or email
              <Input v-model="signInForm.identifier" autocomplete="username" required />
            </Label>

            <Label>
              Password
              <Input
                v-model="signInForm.password"
                autocomplete="current-password"
                minlength="8"
                required
                type="password"
              />
            </Label>

            <Button :disabled="isLoading" type="submit">Sign in</Button>
          </form>
        </TabsContent>

        <TabsContent value="signup">
          <form class="flex flex-col gap-4" @submit.prevent="$emit('sign-up')">
            <Label>
              Username
              <Input v-model="signUpForm.username" autocomplete="username" minlength="3" required />
            </Label>

            <Label>
              Email
              <Input v-model="signUpForm.email" autocomplete="email" required type="email" />
            </Label>

            <Label>
              Password
              <Input
                v-model="signUpForm.password"
                autocomplete="new-password"
                minlength="8"
                required
                type="password"
              />
            </Label>

            <Button :disabled="isLoading" type="submit">Create account</Button>
          </form>
        </TabsContent>
      </Tabs>
    </CardContent>
  </Card>
</template>
