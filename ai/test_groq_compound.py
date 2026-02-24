# ============================================
# test_groq_compound.py - TEST NO LIMIT MODELS
# ============================================

from groq import Groq
import time

# Initialize
client = Groq(api_key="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")

# Test cases
test_prompts = [
    {
        "system": "Sen professional psixologsan. O'zbek tilida javob ber.",
        "user": "Stress qanday boshqariladi?"
    },
    {
        "system": "Sen fitnes treneri. O'zbek tilida javob ber.",
        "user": "Kuniga qancha mashq qilish kerak?"
    },
    {
        "system": "Sen XANNA AI yordamchisan. Do'stona javob ber.",
        "user": "Salom! Men bilan gaplashib berasizmi?"
    }
]

# Models to test
models = [
    "groq/compound",
    "groq/compound-mini",
    "llama-3.3-70b-versatile"
]

print("=" * 80)
print("GROQ MODELS TEST - NO LIMIT vs LIMITED")
print("=" * 80)
print()

for model in models:
    print(f"\n{'=' * 80}")
    print(f"MODEL: {model}")
    print(f"{'=' * 80}\n")
    
    for i, test in enumerate(test_prompts, 1):
        print(f"Test {i}: {test['user'][:50]}...")
        
        try:
            start = time.time()
            
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": test["system"]},
                    {"role": "user", "content": test["user"]}
                ],
                max_tokens=200,
                temperature=0.7
            )
            
            elapsed = time.time() - start
            result = response.choices[0].message.content
            
            print(f"✅ SUCCESS ({elapsed:.2f}s)")
            print(f"Response: {result[:100]}...")
            print()
            
        except Exception as e:
            print(f"❌ ERROR: {str(e)}")
            print()
        
        time.sleep(1)  # Rate limit respect

print("\n" + "=" * 80)
print("TEST COMPLETE!")
print("=" * 80)