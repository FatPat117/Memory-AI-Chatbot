from agent.state import (
    create_state,
    add_action,
    record_observation,
    next_step,
    can_continue,
    finish,
    add_task,
    add_result,
    complete_task,
    get_pending_tasks,
    get_completed_tasks,
    add_memory,
)

from task_planner import decompose_task
from memory import search_semantic_memories, save_memory , save_semantic_memory
from memory_extractor import extract_memory
async def run_agent_loop(user_request, planner, execute_action, format_answer, tools,client):
    """Run the agent loop."""



    #Step 1 Create the initial state
    state = create_state(user_request)

    # Step 1.2 Retrieve the memories from the memory engine
    memories = search_semantic_memories(user_request, top_k=3, threshold=0.6)
    for memory in memories:
        add_memory(state, memory)

    #Step 2 Decompose the user request into tasks
    tasks = decompose_task(user_request)
    for task in tasks:
        add_task(state, task)

    while can_continue(state):
        #Step 3 Generate the next action
        decision = planner(state,tools)
        if decision.strip() == "FINISH":
            answer = format_answer(state)
            save_memory(user_request, answer)
            fact = extract_memory(user_request, answer)
            if fact != "NONE":
                save_semantic_memory(fact)
            finish(state,answer)
            break
        else:
            task,tool = parse_decision(decision)
            if not task or not tool:
                add_result(state, "Error: Invalid decision")
                next_step(state)
                continue
            
            state["current_task"] = task

            #Step 3 Execute the action
            observation = await execute_action(tool, state, client)
            add_action(state, tool)
            record_observation(state, tool, observation)
            #Step 4 Add the result to the state
            add_result(state, observation)

            #Step 5 Mark the task as completed
            if not observation.lower().startswith("error"):
                complete_task(state, task)
            else:
                add_result(state, "Error: " + observation)
            next_step(state)


    return state



def parse_decision(decision):
    """Parse the decision."""
    task = None
    tool = None

    for line in decision.splitlines():
        if line.strip().lower().startswith("task:"):
            task = line.split(":", 1)[1].strip()
        elif line.strip().lower().startswith("tool:"):
            tool = line.split(":", 1)[1].strip()
    return (task.strip() if task else None), (tool.strip() if tool else None)
