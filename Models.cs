using System.Collections.Generic;

namespace RoxxSlave;

public class OperatorProfile
{
    public string Name { get; set; } = "";
    public string Email { get; set; } = "";
    public string Handle { get; set; } = "";
    public string ProviderKey { get; set; } = "";
    public string OperatorId { get; set; } = "";
    public string CreatedAt { get; set; } = "";
}

public class ProviderConfig
{
    public string Provider { get; set; } = "";
    public string Model { get; set; } = "";
    public string ApiKey { get; set; } = "";
    public string BaseUrl { get; set; } = "";
    public bool Active { get; set; }
}

public class ProviderPreset
{
    public string Name { get; init; } = "";
    public string EnvVar { get; init; } = "";
    public string DefaultModel { get; init; } = "";
    public string DefaultBase { get; init; } = "";
    public string Note { get; init; } = "";
}

public static class Providers
{
    public static readonly List<ProviderPreset> Presets = new()
    {
        new() { Name = "ROXX Free (managed)", EnvVar = "", DefaultModel = "opencode/deepseek-v4.1-flash-free", Note = "Free hosted OpenCode models — authentication handled automatically by OpenCode. No API key needed." },
        new() { Name = "OpenRouter", EnvVar = "OPENROUTER_API_KEY", DefaultModel = "anthropic/claude-sonnet-4.5" },
        new() { Name = "Anthropic", EnvVar = "ANTHROPIC_API_KEY", DefaultModel = "claude-sonnet-4-5" },
        new() { Name = "OpenAI", EnvVar = "OPENAI_API_KEY", DefaultModel = "gpt-5" },
        new() { Name = "Google Gemini", EnvVar = "GEMINI_API_KEY", DefaultModel = "gemini-2.5-pro" },
        new() { Name = "Groq", EnvVar = "GROQ_API_KEY", DefaultModel = "llama-4-maverick-17b-128e-instruct" },
        new() { Name = "DeepSeek", EnvVar = "DEEPSEEK_API_KEY", DefaultModel = "deepseek-chat" },
        new() { Name = "Mistral AI", EnvVar = "MISTRAL_API_KEY", DefaultModel = "mistral-large-latest" },
        new() { Name = "xAI", EnvVar = "XAI_API_KEY", DefaultModel = "grok-4" },
        new() { Name = "Together AI", EnvVar = "TOGETHER_API_KEY", DefaultModel = "meta-llama/Llama-4-Maverick-17B-128E-Instruct-Turbo" },
        new() { Name = "Fireworks", EnvVar = "FIREWORKS_API_KEY", DefaultModel = "accounts/fireworks/models/llama-v3p1-405b-instruct" },
        new() { Name = "Cerebras", EnvVar = "CEREBRAS_API_KEY", DefaultModel = "llama-4-maverick-17b-128e-instruct" },
        new() { Name = "Ollama (local)", EnvVar = "OLLAMA_HOST", DefaultModel = "qwen3-coder:30b", DefaultBase = "http://localhost:11434/v1", Note = "No API key required for local models." },
        new() { Name = "Custom OpenAI-compatible", EnvVar = "CUSTOM_API_KEY", DefaultModel = "", Note = "Set Base URL (e.g. https://host/v1) and model id." },
    };

    public static ProviderPreset Get(string name)
    {
        foreach (var p in Presets) if (p.Name == name) return p;
        return Presets[0];
    }
}

public class ProviderRow
{
    public string Display { get; set; } = "";
    public string Sub { get; set; } = "";
    public ProviderConfig Config { get; set; } = new();
}

public class SkillEntry
{
    public string Id { get; set; } = "";
    public string Title { get; set; } = "";
    public string Category { get; set; } = "";
    public List<string> Tags { get; set; } = new();
    public string Summary { get; set; } = "";
    public string File { get; set; } = "";
}

public class ArsenalManifest
{
    public int total { get; set; }
    public Dictionary<string, int> counts { get; set; } = new();
    public List<SkillEntry> entries { get; set; } = new();
}
