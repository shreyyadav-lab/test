 
const API_URL = "http://127.0.0.1:5000/api/tasks";

const taskForm = document.getElementById("taskForm");
const taskInput = document.getElementById("taskInput");
const taskList = document.getElementById("taskList");

let tasks = [];

document.getElementById("currentDate").textContent =
    new Date().toDateString();

// Handle API responses
async function apiRequest(url, options = {}) {
    const response = await fetch(url, options);

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Something went wrong");
    }

    return data;
}

// Load tasks from Flask
async function loadTasks() {
    try {
        tasks = await apiRequest(API_URL);
        displayTasks();
    } catch (error) {
        console.error("Loading error:", error);
        alert("Could not load tasks. Check whether Flask is running.");
    }
}

// Update dashboard statistics
function updateStats() {
    const completed = tasks.filter(task => task.completed).length;
    const pending = tasks.length - completed;

    document.getElementById("totalTasks").textContent = tasks.length;
    document.getElementById("pendingTasks").textContent = pending;
    document.getElementById("completedTasks").textContent = completed;
}

// Display tasks
function displayTasks() {
    taskList.innerHTML = "";

    document.getElementById("emptyMessage").style.display =
        tasks.length === 0 ? "block" : "none";

    tasks.forEach(task => {
        const li = document.createElement("li");
        li.className = "task-item";

        const name = document.createElement("span");
        name.className = "task-name";
        name.textContent = task.name;

        if (task.completed) {
            name.classList.add("completed");
        }

        const actions = document.createElement("div");
        actions.className = "task-actions";

        // Complete / Undo button
        const completeBtn = document.createElement("button");
        completeBtn.className = "complete-btn";
        completeBtn.textContent = task.completed ? "Undo" : "Complete";

        completeBtn.addEventListener("click", async () => {
            try {
                await apiRequest(`${API_URL}/${task.id}`, {
                    method: "PATCH",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        completed: !task.completed
                    })
                });

                await loadTasks();
            } catch (error) {
                alert(error.message);
            }
        });

        // Delete button
        const deleteBtn = document.createElement("button");
        deleteBtn.className = "delete-btn";
        deleteBtn.textContent = "Delete";

        deleteBtn.addEventListener("click", async () => {
            try {
                await apiRequest(`${API_URL}/${task.id}`, {
                    method: "DELETE"
                });

                await loadTasks();
            } catch (error) {
                alert(error.message);
            }
        });

        actions.append(completeBtn, deleteBtn);
        li.append(name, actions);
        taskList.appendChild(li);
    });

    updateStats();
}

// Add new task
taskForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const taskName = taskInput.value.trim();

    if (taskName === "") return;

    try {
        await apiRequest(API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                name: taskName
            })
        });

        taskInput.value = "";
        await loadTasks();

    } catch (error) {
        alert(error.message);
    }
});

// Load tasks when page opens
loadTasks();
