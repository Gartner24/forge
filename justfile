go_modules := "core shared fluxforge smeltforge watchforge sparkforge hearthforge penforge"

default:
    @just --list

build-all:
    just core/build
    just fluxforge/build
    just smeltforge/build
    just watchforge/build
    just sparkforge/build
    just hearthforge/build
    just penforge/build

test-all:
    for m in {{go_modules}}; do go -C $m test ./... || exit 1; done
    cargo test --manifest-path gateway/Cargo.toml

# needs golangci-lint (pinned in .mise.toml: run `mise install`)
lint:
    for m in {{go_modules}}; do (cd $m && golangci-lint run ./...) || exit 1; done

fmt:
    gofmt -l -w {{go_modules}}

release module version:
    git tag {{module}}/v{{version}}
    git push origin {{module}}/v{{version}}

clean:
    rm -rf dist/
    cargo clean --manifest-path gateway/Cargo.toml
