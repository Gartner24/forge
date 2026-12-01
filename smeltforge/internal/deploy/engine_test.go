package deploy

import (
	"context"
	"path/filepath"
	"strings"
	"testing"

	"github.com/gartner24/forge/smeltforge/internal/registry"
)

func newTestEngine(t *testing.T, projects ...*registry.Project) *Engine {
	t.Helper()
	tmp := t.TempDir()
	t.Setenv("HOME", tmp)
	reg, err := registry.Load(filepath.Join(tmp, "projects.json"))
	if err != nil {
		t.Fatal(err)
	}
	for _, p := range projects {
		if err := reg.Add(p); err != nil {
			t.Fatal(err)
		}
	}
	e, err := NewEngine(reg, nil, nil)
	if err != nil {
		t.Fatalf("NewEngine: %v", err)
	}
	return e
}

func wantErr(t *testing.T, err error, substr string) {
	t.Helper()
	if err == nil {
		t.Fatalf("expected error containing %q, got nil", substr)
	}
	if !strings.Contains(err.Error(), substr) {
		t.Fatalf("error %q does not contain %q", err, substr)
	}
}

func TestDeployUnknownProject(t *testing.T) {
	e := newTestEngine(t)
	_, err := e.Deploy(context.Background(), "nope", "cli")
	wantErr(t, err, "nope")
}

func TestDeployUnknownSourceType(t *testing.T) {
	e := newTestEngine(t, &registry.Project{ID: "app", Source: registry.Source{Type: "ftp"}})
	_, err := e.Deploy(context.Background(), "app", "cli")
	wantErr(t, err, "unknown source type")
}

func TestRollbackUnknownProject(t *testing.T) {
	e := newTestEngine(t)
	wantErr(t, e.Rollback(context.Background(), "nope"), "nope")
}

func TestRollbackNoPreviousImage(t *testing.T) {
	e := newTestEngine(t, &registry.Project{ID: "app", Source: registry.Source{Type: "registry", Image: "x:1"}})
	wantErr(t, e.Rollback(context.Background(), "app"), "no previous image")
}

func TestSyncGitRejectsBadInput(t *testing.T) {
	ws := filepath.Join(t.TempDir(), "ws")
	cases := []struct{ repo, branch, want string }{
		{"https://example.com/r.git", "main;x", "invalid branch"},
		{"https://example.com/r.git", "$(id)", "invalid branch"},
		{"file:///etc", "main", "invalid repo URL"},
		{"--upload-pack=x", "main", "invalid repo URL"},
		{"/tmp/repo", "main", "invalid repo URL"},
	}
	for _, c := range cases {
		wantErr(t, syncGit(c.repo, c.branch, ws), c.want)
	}
}

func TestBlueGreenName(t *testing.T) {
	if got := blueGreenName("app", "green"); got != "smeltforge-app-green" {
		t.Fatalf("blueGreenName = %q", got)
	}
}
