"""Restore documented effort controls when neither Codex nor ChatGPT's catalog describes them.

T3 0.1.13 already falls back to the reasoning levels in ChatGPT's own model catalog when
Codex hasn't listed a model yet. This adds the documented levels for gpt-6.1-sol only when
both are missing, and never replaces controls T3 already found.
"""
import re

MARKER = '"olympus-codex-effort-v2"'
HELPER = '''function olympusCodexModelCapabilities(slug, capabilities) {
	if (slug !== "gpt-6.1-sol" || capabilities?.optionDescriptors?.some((option) => option.id === "reasoningEffort")) return capabilities;
	const reasoning = mapCodexModelCapabilities({
		id: slug,
		model: slug,
		displayName: slug,
		description: "",
		hidden: false,
		isDefault: false,
		defaultReasoningEffort: "medium",
		supportedReasoningEfforts: ["low", "medium", "high", "xhigh", "max"].map((reasoningEffort) => ({ reasoningEffort, description: "" }))
	}).optionDescriptors.filter((option) => option.id === "reasoningEffort");
	return createModelCapabilities({ optionDescriptors: [...(capabilities?.optionDescriptors ?? []), ...reasoning] });
}
'''


def reasoning_controls(source):
    if MARKER in source:
        return source
    anchor = 'const chatGptModels = fn("chatGptModels")'
    original = 'capabilities: native?.capabilities ?? catalogCapabilities,'
    helpers = all(re.search(rf'\bas {name}\b', source) for name in ("createModelCapabilities", "mapCodexModelCapabilities"))
    if source.count(anchor) != 1 or source.count(original) != 1 or not helpers:
        raise ValueError("Unsupported T3 version: ChatGPT model capabilities mapping changed")
    replacement = 'capabilities: olympusCodexModelCapabilities(model.slug, native?.capabilities ?? catalogCapabilities),'
    return source.replace(anchor, MARKER + ';\n' + HELPER + anchor, 1).replace(original, replacement, 1)
