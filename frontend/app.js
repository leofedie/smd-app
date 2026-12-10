
const accounts = document.querySelector("#accounts");
const transactions = document.querySelector("#transactions tbody");
const form = document.querySelector("#new-transaction");
const message = document.querySelector("#message");

function showMessage(text, isError = false) {
    message.textContent = text;
    message.className = isError ? "error" : "ok";
}

async function request(path, options = {}) {
    const response = await fetch(API_BASE + path, options);

    if (!response.ok) {
        const status = `${response.status} ${response.statusText}`;

        if (!response.headers.get("content-type")?.includes("application/json")) {
            throw new Error(status);
        }

        const error = await response.json();

        const detail = Array.isArray(error.detail)
            ? error.detail.map(item =>
                `${item.loc.at(-1)}: ${item.msg}`
              ).join("; ")
            : error.detail;

        throw new Error(detail ? `${status}: ${detail}` : status);
    }

    if (response.status === 204) {
        return null;
    }

    return response.json();
}

function renderAccounts(rows) {
    accounts.replaceChildren();

    for (const account of rows) {
        const item = document.createElement("li");
        item.textContent = `${account.name}: €${account.balance}`;
        accounts.append(item);
    }
}

function renderTransactions(rows) {
    transactions.replaceChildren();

    for (const transaction of [...rows].reverse()) {
        const row = document.createElement("tr");

        for (const field of [
            "id", "date", "account",
            "description", "category", "amount"
        ]) {
            const cell = document.createElement("td");
            cell.textContent = transaction[field];

            if (field === "amount") {
                cell.className = "amount";
            }

            row.append(cell);
        }

        const action = document.createElement("td");
        const button = document.createElement("button");

        button.textContent = "Delete";
        button.addEventListener("click", async () => {
            try {
                await request(`/transactions/${transaction.id}`, {
                    method: "DELETE"
                });
                await refresh();
                showMessage("Transaction deleted.");
            } catch (error) {
                showMessage(error.message, true);
            }
        });

        action.append(button);
        row.append(action);
        transactions.append(row);
    }
}

async function refresh() {
    const [accountRows, transactionRows] = await Promise.all([
        request("/accounts"),
        request("/transactions")
    ]);

    renderAccounts(accountRows);
    renderTransactions(transactionRows);
}

form.addEventListener("submit", async event => {
    event.preventDefault();

    const data = Object.fromEntries(new FormData(form));

    try {
        await request("/transactions", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(data)
        });

        form.reset();
        await refresh();
        showMessage("Transaction added.");
    } catch (error) {
        showMessage(error.message, true);
    }
});

refresh().catch(error => showMessage(error.message, true));
