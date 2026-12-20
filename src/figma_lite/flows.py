"""ui/flows/flows.yaml: named flows of steps {screen, control, to} (FLW-01)."""

from pydantic import BaseModel, ConfigDict, Field

from figma_lite.project import UiProject, load_yaml


class FlowStep(BaseModel):
    model_config = ConfigDict(extra="forbid")
    screen: str
    control: str
    to: str
    state: str | None = None
    to_state: str | None = None
    say: str | None = Field(default=None, description="What the step shows, for the board.")


class Flow(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    steps: list[FlowStep]


class FlowsFile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    flows: list[Flow] = Field(default_factory=list)


def load_flows(project: UiProject) -> FlowsFile:
    if not project.flows_file.is_file():
        return FlowsFile()
    return load_yaml(project.flows_file, FlowsFile, root=project.root)
