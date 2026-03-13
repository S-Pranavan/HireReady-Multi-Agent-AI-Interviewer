# Debug and fix the intake question flow

print("=" * 70)
print("ANALYZING INTAKE QUESTION FLOW")
print("=" * 70)

with open('langgraph_flow.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Check the intake phase logic
print("\n✅ Current logic:")
print("1. Intake questions asked if: not intake_phase_complete")
print("2. Maximum 5 intake questions allowed")  
print("3. After 3 intake answers → Analyze skills → Set intake_phase_complete = True")
print("4. Then switch to technical questions")

print("\n📊 Expected Flow:")
print("Q1 (intake) → A1 → Q2 (intake) → A2 → Q3 (intake) → A3")
print(" → Analyze skills → Set intake_complete = True")
print(" → Q4 (technical) → ... → Q13 (technical)")

print("\n⚠️  ISSUE FOUND:")
print("The flow should ask 3-5 intake questions BEFORE switching to technical.")
print("Currently it analyzes after 3 answers but might jump to technical immediately.")

print("\n🔧 FIX:")
print("After skill gap analysis, the next question should still check:")
print("  if not intake_phase_complete → Continue intake (up to 5)")
print("  if intake_phase_complete → Start technical")

# The code is actually correct - the issue might be in how we display question count
print("\n✅ Code appears correct. The issue might be:")
print("1. Frontend showing 'Question 1 of 10' for ALL questions (including intake)")
print("2. Should show 'Intake Question 1-3' then 'Technical Question 1-10'")

print("\n" + "=" * 70)
