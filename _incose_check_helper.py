import pandas as pd

from langchain_ollama import OllamaLLM
from langchain_ollama import ChatOllama

#
df_rules = pd.read_csv("./data/df_INCOSE_rules.csv")
df_examples = pd.read_csv("./data/df_INCOSE_examples.csv", sep=";")

# rule groupings
rule_groupings = {
    "specificity_and_precision": {
        "rules": ["R4", "R5",
                  "R6", "R22", "R33", "R34"],
        "description": "These rules ensure statements are explicit, precise, and include necessary details such as units of measure and clear definitions.",
    },
    "avoiding_vagueness_and_ambiguity": {
        "rules": ["R7", "R8", "R9", "R10", "R20", "R35"],
        "description": "These rules aim at eliminating vague language and ambiguous terms to enhance clarity and understanding.",
    },
    "structural_consistency_and_clarity": {
        "rules": ["R18", "R21", "R24", "R25"],
        "description": "These rules ensure that requirement statements are well-structured, clear, and do not mix multiple actions or conditions in a single statement.",
    },
    "clarity_in_context_and_conditions": {
        "rules": ["R3", "R23", "R27", "R28", "R31"],
        "description": "These rules focus on the clear expression of conditions and context to avoid assumptions and ensure statements apply unambiguously.",
    },
    "consistency_in_terms_and_units": {
        "rules": ["R36", "R37", "R38"],
        "description": "These rules emphasize the consistent use of terms, acronyms, and units of measure throughout the documentation to avoid confusion.",
    }
}

prompt_check = '''You are an assistant helping a Component Responsible at Mercedes-Benz formulate well-written requirement statements in accordance with INCOSE guidelines.
These statements are part of a larger document that might contain references and definitions not immediately visible in the Input Requirement provided.

Your task is to:
- Check whether the Input Requirement adheres to the given set of INCOSE rules.
- If the Input Requirement refers to other documents or entities, assume that these references are explained or detailed elsewhere in the complete requirements document. Therefore, do not flag it for not explaining a reference within the Input Requirement itself.
- The Input Requirement is usually well-written, requiring only minor improvements if any. Only flag rules that are clearly and directly violated. Base your decision solely on the content of the Input Requirement.
- Output "True" if the Input Requirement adheres to all relevant rules, and "False" if it violates at least one rule.
- Provide a list of rules that the requirement violated. If all rules are passed, output an empty list.
- Output a concise explanation of why certain rules were flagged as not passed, including specific aspects of the requirement that led to this conclusion.

Expected Output Format:
- Decision: [True/False]
- Rules that did not pass: [List of rules e.g., 'R2', 'R3']
- Explanation: [Concise explanation of the decision]

{rules_description}
Each INCOSE rule is presented along with examples of Unacceptable and Improved cases to guide your decision.

Here are the INCOSE rules and their examples: 
{rules_definition_and_examples} 

Input Requirement:
{requirement}

Output:
'''

prompt_improve = '''You are an assistant helping a Component Responsible at Mercedes-Benz formulate well-written requirement statements in accordance with INCOSE guidelines.
Your task is to improve an Unacceptable statement following INCOSE guidelines. You will see some examples of Unacceptable statements and how to make them better.
These examples are just to show you how to improve the statement, but they are not about the statement itself.
The improvement should be minor.

Here are the examples:
{prompt_examples}

Unacceptable:
{statement}

Improved:
'''

myPrompt="""You are an assistant helping a Component Responsible at Mercedes-Benz formulate well-written requirement statements in accordance with INCOSE guidelines.
These statements are part of a larger document that might contain references and definitions not immediately visible in the Input Requirement provided.

Your task is to:
- Check whether the Input Requirement adheres to the given set of INCOSE rules.
- If the Input Requirement refers to other documents or entities, assume that these references are explained or detailed elsewhere in the complete requirements document. Therefore, do not flag it for not explaining a reference within the Input Requirement itself.
- The Input Requirement is usually well-written, requiring only minor improvements if any. Only flag rules that are clearly and directly violated. Base your decision solely on the content of the Input Requirement.
- Output "True" if the Input Requirement adheres to all relevant rules, and "False" if it violates at least one rule.
- Provide a list of rules that the requirement violated. If all rules are passed, output an empty list.
- Output a concise explanation of why certain rules were flagged as not passed, including specific aspects of the requirement that led to this conclusion.

Expected Output Format:
- Decision: [True/False]
- Rules that did not pass: [List of rules e.g., 'R2', 'R3']
- Explanation: [Concise explanation of the decision]

These rules ensure statements are explicit, precise, and include necessary details such as units of measure and clear definitions.
Each INCOSE rule is presented along with examples of Unacceptable and Improved cases to guide your decision.

Here are the INCOSE rules and their examples: 

Rule: R4
Definition:
Define all terms used within the need statement and requirement statement within an associated glossary and/or data dictionary.
Unacceptable Examples:
The <SOI> shall display the current time as defined in <Display Standard xyz>.
Improved Examples:
The <SOI> shall display the Current_Time as defined in <Display Standard xyz>.

Rule: R5
Definition:
Use the definite article "the” rather than the indefinite article "a”.
Unacceptable Examples:
The <SOI> shall provide a time display.
Improved Examples:
The <SOI> shall display the Current_Time as defined in <display standard xyz>.

Rule: R6
Definition:
When stating quantities, all numbers should have appropriate and consistent units of measure explicitly stated using a common measurement system in terms of the thing the number refers.
Unacceptable Examples:
With power applied, The Circuit_Board shall <…> a temperature of less than 30 degrees.
Improved Examples:
With power applied, The Circuit_Board shall <…> a temperature of less than 30 degrees Celsius.

Unacceptable Examples:
The <SOI> shall establish communications as defined in <ICD xyz> with at least 4 in less than or equal to 10 seconds.
Improved Examples:
The <SOI> shall <establish communications> as defined in <ICD xyz> with at least 4 satellites in less than or equal to 10 seconds

Unacceptable Examples:
The Fuel_System shall have a maximum fuel volume of 60 l
Improved Examples:
The Fuel_System shall have a maximum Fuel_Tank volume of 60 l

Unacceptable Examples:
When the Fuel_System detects the Fuel_Tank volume is less than 500 ml, the Fuel_System shall notify the operator within 1 second.
Improved Examples:
When the Fuel_System detects the Fuel_Tank volume is less than 0.5 l, the Fuel_System shall notify the operator within 1 second.

Rule: R22
Definition:
Enumerate sets explicitly instead of using a group noun to name the set.
Unacceptable Examples:
The thermal control system shall manage temperature-related functions.
Improved Examples:
The Thermal_Control_System shall update the display of System_Temperature every 10 +/- 1 seconds. The Thermal_Control_System shall maintain the System_Temperature between 95°C and 98°C. The Thermal_Control_System shall store the history of System_Temperature.

Unacceptable Examples:
The thermal control system shall monitor system temperature.
Improved Examples:
The Thermal_Control_System shall update the display of System_Temperature every 10 +/- 1 seconds. The Thermal_Control_System shall maintain the System_Temperature between 95°C and 98°C. The Thermal_Control_System shall store the history of System_Temperature.

Rule: R33
Definition:
Define each quantity with a range of values appropriate to the entity to which the quantity applies and against which the entity will be verified or validated.
Unacceptable Examples:
The Pumping_Station shall maintain the flow of water at 100 liters per second for 30 minutes.
Improved Examples:
When in operations, the Pumping_Station shall maintain Water_Flow at 100 ±10 liters for a minimum of 30 minutes.

Unacceptable Examples:
The Flight_Information_System shall display the current altitude to approximately 1 meter resolution.
Improved Examples:
The Flight_Information_System shall display Current_Altitude with an accuracy of ±1 meter.

Unacceptable Examples:
The <SOI> shall limit arsenic contamination in the drinking water to allowable levels. Rationale: Arsenic contamination in drinking water can cause health problems.
Improved Examples:
The <SOI> shall limit arsenic contamination in the drinking water to less than10 parts per billion. Rationale Attribute (A1): EPA set the arsenic standard for drinking water at 10 ppb (or 0.010 parts per million). The EPA has determined that concentrations of this level or less will protect consumers from the effects of long-term, chronic exposure to arsenic.

Unacceptable Examples:
The <SOI> shall limit arsenic contamination in the drinking water to 1 part per trillion. Rationale Attribute (A1): Arsenic contamination in drinking water can cause health problems.
Improved Examples:
The <SOI> shall limit arsenic contamination in the drinking water to less than10 parts per billion. Rationale Attribute (A1): EPA set the arsenic standard for drinking water at 10 ppb (or 0.010 parts per million). The EPA has determined that concentrations of this level or less will protect consumers from the effects of long-term, chronic exposure to arsenic.

Rule: R34
Definition:
Provide specific measurable performance targets appropriate to the entity to which the need or requirement is stated and against which the entity will be verified to meet.
Unacceptable Examples:
The <SOI> shall use minimum power.
Improved Examples:
The <SOI> shall consume less than or equal to 50W of mains power.

Unacceptable Examples:
The engine shall achieve an emissions level that is at least 5% less than the competition’s emission levels 2 years from now.
Improved Examples:
The Engine shall achieve an emissions level that is less than or equal to xxx.

Unacceptable Examples:
The <SOI> shall conform to best practices for spurious emissions.
Improved Examples:
The <SOI> shall limit Spurious_Emissions in accordance with <Clause xab of Standard XYZ>.
 

Input Requirement:
The contractor shall require the written consent of the client if (in the course of performance) the contractor wishes to deviate from the reqirements described in the cited documents.

Output:
"""



# Default Settings
stop_sequences=["\n\n"]
#num_ctx=1024
#model_id = "granite3-dense:8b"
model_id = "granite3.1-dense"
temperature = 0.1
repetition_penalty=1.1
top_k = 50
top_p = float(0.8)
keep_alive = None
num_predict = 1024



import ast

def highlight_rule(df_rules, df_examples, rule):
    df_rule = df_rules.loc[df_rules["Rule #"]==rule, ["Rule #", "Definition", "Elaboration", "Examples"]].reset_index(drop=True).to_dict()
    df_rule_example = df_examples.loc[df_examples["Rule #"]==rule,:]
    rule_text = f"""Rule: {rule}\nDefinition:\n{df_rule["Definition"][0]}"""

    for _, row in df_rule_example.iterrows():
        rule_text = f'{rule_text}\nUnacceptable Examples:\n{row["Unacceptable"]}\nImproved Examples:\n{row["Improved"]}\n'
    return(rule_text)

def INCOSE_rules_check(statement, rule_groupings, model, prompt=prompt_check):
    print(statement)
    results = {}
    for rule_group, value in rule_groupings.items():
        rules_to_check = rule_groupings[rule_group]
        print(rule_group + ": " + str(rules_to_check['rules']))
        results[rule_group] = {}
        rules_text = ""
        for rule in rules_to_check['rules']:
            # rules_text = rules_text + "\n" + highlight_rule(rule)
            rules_text = rules_text + "\n" + highlight_rule(df_rules, df_examples, rule)
        filled_prompt_text = prompt.format(rules_description=rules_to_check['description'], rules_definition_and_examples=rules_text, requirement=statement)
        #print(80*"_")
        #print(filled_prompt_text)
        #result = model.generate(prompts=[filled_prompt_text])
        result = model.invoke(filled_prompt_text)
        #results[rule_group] = result.generations[0][0].text
        results[rule_group] = result.content
    return results

def extract_LLM_results(results, patterns=['Decision', 'Rules that did not pass', 'Explanation']):
    structured_results = {}
    explanation = ""
    #for category, content in results.items():
        #print(category)
        #print(content)
        #print(80*"-")
    #print(80*"#")
    for category, content in results.items():
        #print(80*"*")
        #print(category)
        #print(content)
        #print(80*"-")
        parts = content.split('\n')
        #print(f"content has {len(parts)} parts")
        if len(parts) > 0 and patterns[0] in parts[0]:
            decision = eval(parts[0].split(patterns[0] + ":")[1].strip())
        if len(parts) > 1 and patterns[1] in parts[1]:
            rules_part = parts[1].split(patterns[1] + ":")[1].strip()
            try:
                rules_not_passed = eval(rules_part)
            except Exception as error:
                print("An error occurred:", error)
                print(rules_part, parts[1])
                rules_not_passed = []
        if len(parts) > 2 and patterns[2] in parts[2]:
            explanation = parts[2].split(patterns[2] + ":")[1].strip()
            if (decision == False) & (explanation == ""):
                explanation = '\n'.join(parts[3:len(parts)])
        structured_results[category] = {
            patterns[0]: decision,
            patterns[1]: rules_not_passed,
            patterns[2]: explanation
        }
    return structured_results

# Get INCOSE unacceptable and improved pairs
def get_INCOSE_examples(df_rules, df_examples, rule):
    df_rule = df_rules.loc[df_rules["Rule #"] == rule, ["Examples"]].reset_index(drop=True).to_dict()
    df_rule_example = df_examples.loc[df_examples["Rule #"] == rule, :]
    rule_text = ""
    for _, row in df_rule_example.iterrows():
        rule_text = f'{rule_text}\nUnacceptable:\n{row["Unacceptable"]}\nImproved:\n{row["Improved"]}\n'
    return rule_text

# Get improved requirement statement following the INCOSE guidelines and examples
def get_improved_requirement_statement(df_rules, df_examples, example_groups, statement, model, prompt=prompt_improve):
    prompt_examples = ""
    for group in example_groups:
        for rule in rule_groupings[group]['rules']:
            rule_examples = get_INCOSE_examples(df_rules, df_examples, rule)
            prompt_examples = prompt_examples + "\n" + rule_examples
    filled_prompt_text = prompt.format(prompt_examples=prompt_examples, statement=statement)
    print(filled_prompt_text)
    myResult = model.generate(prompts=[filled_prompt_text])
    print(myResult)
    result = myResult.generations[0][0].text
    return result

def INCOSE_rules_check_and_improvement(df_rules, df_examples, statement, rule_groupings, model, prompt_check=prompt_check, prompt_improve=prompt_improve):
    results = INCOSE_rules_check(statement, rule_groupings, model, prompt=prompt_check)
    results_dict = extract_LLM_results(results)
    example_groups = [key for key, result in results_dict.items() if result['Decision'] == False]
    improved_statement = statement
    if example_groups:
        improved_statement = get_improved_requirement_statement(df_rules, df_examples, example_groups, statement, model, prompt=prompt_improve)
    else:
        improved_statement = "The statement follows all INCOSE guidelines."
    return results_dict, improved_statement