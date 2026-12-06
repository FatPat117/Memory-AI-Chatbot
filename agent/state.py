def create_state(user_request, max_steps=5): 
    """Create a state for the agent to use."""
    return {
        "user_request": user_request,
        "tasks": [],
        "current_task": None,
        "current_step": 0,
        "results": [],
        "max_steps": max_steps,
        "memories": [], #List of memories retrieved from the memory engine
        "actions": [],
        "observations": [],
        "isFinished": False,
        "final_answer": ""
    }

def add_memory(state, memory):
    """Add a memory to the state."""
    state["memories"].append(memory)
    
def add_task(state, task):
    """Add a task to the state."""
    state["tasks"].append({
        "task": task,
        "status": "pending"
    })

def complete_task(state, task):
    """Complete a task."""
    for item in state["tasks"]:
        if item["task"] == task:
            item["status"] = "completed"
            break


def add_action(state, action):
    """Add an action to the state."""
    state["actions"].append(action)

def add_result(state, result):
    """Add a result to the state."""
    state["results"].append(result)
    
def get_pending_tasks(state):
    """Get the pending tasks."""
    return [task for task in state["tasks"] if task["status"] == "pending"]

def get_completed_tasks(state):
    """Get the completed tasks."""
    return [task for task in state["tasks"] if task["status"] == "completed"]

def record_observation(state,action, observation):
    """Record an observation for an action."""
    state["observations"].append({
        "step": state["current_step"],
        "action": action,
        "observation": observation
    })

def next_step(state):
    """Move to the next step."""
    state["current_step"] += 1

def can_continue(state):
    """Check if the agent can continue."""
    return (
        not state["isFinished"] and
        state["current_step"] < state["max_steps"]
    )



def finish(state,answer):
    """Finish the agent."""
    state["isFinished"] = True
    state["final_answer"] = answer


    