from agent.state import *

state = create_state("Generate a password and tell me the current time.")

print("Initial state:")
print(state)

add_action(state, "Generate a password")
record_observation(state, "Generate a password", "Password generated: 1234567890")
next_step(state)

print("State after action and observation:")
print(state)

print("Can continue:", can_continue(state))

next_step(state)

print("State after next step:")
print(state)

print("Can continue:", can_continue(state))

finish(state, "The password is 1234567890 and the current time is 12:00 PM.")

print("State after finish:")
print(state)

print("Can continue:", can_continue(state))

print("Final answer:", state["final_answer"])