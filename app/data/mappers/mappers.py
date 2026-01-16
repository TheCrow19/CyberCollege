from app.data.repository.model.model import ScheduleDataModel, WeekScheduleDataModel
from app.domain.services.model.model import ScheduleModel, WeekScheduleModel


def schedule_model_to_data_model(model: ScheduleModel) -> ScheduleDataModel:
    return ScheduleDataModel(
        group=model.group,
        period=model.period,
    )

def week_schedule_model_to_domain_model(model: WeekScheduleDataModel) -> WeekScheduleModel:
    return WeekScheduleModel(
        schedule=model.schedule,
        period=model.period,
    )