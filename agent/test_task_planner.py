from task_planner import decompose_task

user_request = "Generate a password for my new account and tell me the current time"

tasks = decompose_task(user_request)

print(tasks)