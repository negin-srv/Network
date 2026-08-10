document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".like-form").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            event.preventDefault();
            fetch(form.action, {
                method: "POST",
                headers: {
                    "X-CSRFToken": form.querySelector("[name=csrfmiddlewaretoken]").value
                }
            })
            .then(response => response.json())
            .then(data => {
                console.log(data);
                const button = form.querySelector("button");
                const likesCount = form.nextElementSibling;
                likesCount.innerHTML = `Likes: ${data.likes}`;
                if (data.is_liked) {
                    button.innerHTML = "Unlike";
                } else {
                    button.innerHTML = "Like";
                }
            });
        });
    });

    document.querySelectorAll(".edit-button").forEach(button => {
        button.addEventListener("click", event => {
            const postId = button.dataset.postId;
            const post = button.parentElement;
            const content = post.querySelector(".post-content");
            const textarea = document.createElement("textarea");
            textarea.value = content.innerHTML;
            const saveButton = document.createElement("button");
            saveButton.innerHTML = "Save";
            saveButton.type = "button";
            saveButton.addEventListener("click", () => {
                fetch(`/edit/${postId}`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/x-www-form-urlencoded",
                        "X-CSRFToken": document.querySelector(
                            "[name=csrfmiddlewaretoken]"
                        ).value
                    },
                    body: `content=${encodeURIComponent(textarea.value)}`
                })
                .then(response => response.json())
                .then(data => {
                    content.innerHTML = data.content;
                textarea.replaceWith(content);
                saveButton.replaceWith(button);
                });
            });
            content.replaceWith(textarea);
            button.replaceWith(saveButton);
        });
    });
});