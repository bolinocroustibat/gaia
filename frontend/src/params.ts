import { defineParams } from "@sveltejs/kit/params"

export const params = defineParams({
	fr: (param) => (param === "fr" ? param : undefined),
})
