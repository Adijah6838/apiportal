dockerfile_content = """FROM golang:1.21-alpine
WORKDIR /app
COPY go.mod ./
RUN go mod download
COPY . .
RUN go mod tidy
RUN go build -o main .
EXPOSE 8007
CMD ["./main"]
"""
with open("backend/Dockerfile", "w", encoding="utf-8", newline="\n") as f:
    f.write(dockerfile_content)
print("Dockerfile updated to include 'go mod tidy'!")
