from agent.state import (
    create_state,
    add_action,
    record_observation,
    next_step,
    can_continue,
    finish,
    add_task,
    add_result,
    add_memory,
)

from agent.task_planner import decompose_task
from memory import search_semantic_memories, save_memory, save_semantic_memory
from agent.memory_extractor import extract_memory


async def run_agent_loop(user_request, planner, execute_action, format_answer, tools, client):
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

    names = {tool.name for tool in tools}
    while can_continue(state):
        action = planner(state, tools)
        if isinstance(action, dict) and action.get("tool") == "FINISH":
            break
        if (not isinstance(action, dict)
                or not isinstance(action.get("tool"), str)
                or action["tool"] not in names
                or not isinstance(action.get("arguments"), dict)):
            record_observation(state, "invalid", "Error: invalid tool or arguments")
            next_step(state)
            continue

        task_id = action.get("task_id")
        if (type(task_id) is not int or not 0 <= task_id < len(state["tasks"])
                or state["tasks"][task_id]["status"] != "pending"):
            add_result(state, "Error: expected the index of a pending task")
            next_step(state)
            continue
        task = state["tasks"][task_id]
        state["current_task"] = task["task"]

        observation = await execute_action(action, state, client)
        add_action(state, action)
        record_observation(state, action, observation)
        add_result(state, observation)
        if not observation.lower().startswith("error"):
            task["status"] = "completed"
        next_step(state)

    answer = format_answer(state)
    finish(state, answer)
    save_memory(user_request, answer)
    fact = extract_memory(user_request, answer).rsplit("</think>", 1)[-1].strip()
    if fact and fact.upper() != "NONE":
        save_semantic_memory(fact)
    return state
