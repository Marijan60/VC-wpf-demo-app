# CLAUDE.md

Guidance for AI assistants working in this repository.

## Overview

**UniversityWPF** is a Windows desktop demo application (.NET Framework / WPF) for
managing university data — students, teachers, disciplines, exams, and grades. It
showcases several Telerik UI for WPF controls across a tree-navigated shell:

- **Inputs** — forms to add/delete students and teachers
- **Spreadsheet** — Telerik `RadSpreadsheet` loaded from an `.xlsx` file
- **Chart** — grade/data visualization
- **Grid** — `RadGridView` tabular view
- **Scheduler** — `RadScheduleView` appointments
- **Report** — Telerik Reporting viewer (`.trdp`)

It is a demo, **not** a production app: data is persisted both to SQL Server and to
local XML files (see *Architecture*).

## Solution structure

The solution is `UniversityWPF.sln` at the repo root with four projects:

| Folder            | Assembly / Project | Target framework      | Responsibility |
|-------------------|--------------------|-----------------------|----------------|
| `UniversityWPF/`  | `UniversityWPF`    | .NET Framework **4.7.2** | WPF UI (startup project): Views, ViewModels, Commands, App/DI bootstrap |
| `Service/`        | `Service`          | .NET Framework 4.6.1  | Business logic: `StudentService`, `TeacherService`, `AppointmentService`, validation |
| `Domain/`         | `Domain`           | .NET Framework 4.6.1  | Entities: `Student`, `Teacher`, `Discipline`, `Exam`, `Grade` (in `Domain/Models/`) |
| `Infrastructure/` | **`DataAccess`**   | .NET Framework 4.6.1  | EF6 `StudentDbContext`, `UnitOfWork`, `GenericRepository`, local XML persistence |

Note: the `Infrastructure/` folder builds an assembly named **`DataAccess`**
(`Infrastructure/DataAccess.csproj`).

Projects use the **legacy `.csproj` format** (ToolsVersion 15.0) with
`packages.config` for NuGet. Key packages: EntityFramework 6.2.0, Unity 5.11.1 (IoC),
Telerik UI for WPF + Telerik Reporting 2019.2.

## Architecture

Layered MVVM. Data and calls flow top-to-bottom; dependencies point inward toward
`Domain`:

```
View (XAML UserControl, no logic)
   ↓  DataContext binding
ViewModel (INotifyPropertyChanged, ICommand)
   ↓  constructor-injected services
Service (StudentService / TeacherService / AppointmentService + validation)
   ↓
Domain (entities + DataAnnotations)
   ↓
Infrastructure / DataAccess (UnitOfWork → GenericRepository)
   ↓
SQL Server Express  +  local XML files   (dual persistence)
```

- **Navigation**: `MainWindow.xaml` hosts a `RadTreeView` (Inputs / Spreadsheet /
  Chart / Grid / Scheduler / Report) and a single `ContentControl` bound to `{Binding}`.
  `MainWindow.xaml.cs` (`RadTreeView_ItemClick`) swaps the window `DataContext` to the
  selected ViewModel. WPF resolves the matching View via the `DataTemplate`s declared
  in `MainWindow.xaml` (`DataType="{x:Type viewmodels:XxxViewModel}"` → `views:XxxView`).
- **Persistence is dual**: services write through `UnitOfWork`/EF6 to SQL Server
  (`.\SQLEXPRESS`, catalog `Students`) **and** serialize to local XML
  (`Infrastructure/Local/`, `IUniversityLocalContext`). Keep both paths in mind when
  changing data operations.

## Build & run

> **This is a Windows-only .NET Framework + WPF solution. It does not build on this
> Linux container.** Build and run it from Windows.

- Requires: Visual Studio 2017+ (or `msbuild`) on Windows, **SQL Server Express**, and
  a licensed install of **Telerik UI for WPF / Telerik Reporting 2019.2** (referenced
  assemblies are not redistributed in this repo).
- Restore NuGet packages (driven by each project's `packages.config`), then build:
  `msbuild UniversityWPF.sln /t:Restore;Build` (or Build in Visual Studio).
- Startup project: **UniversityWPF**.
- Database: EF6 migrations live in `Infrastructure/Migrations/`; the connection
  targets `.\SQLEXPRESS` / `Students`.
- **There are no automated tests and no CI** in this repository. Do not invent build,
  test, or lint commands — none are configured (no `.editorconfig`, no analyzers, no
  `global.json`).

## Key conventions

Follow the existing patterns when adding code:

- **MVVM strictly**: put logic in ViewModels, not in View code-behind. The `*.xaml.cs`
  files are minimal by design.
- **Dependency injection** via Unity, configured in `UniversityWPF/App.xaml.cs`
  (`OnStartup`). Services are registered with `TransientLifetimeManager`; the container
  is also stored in `Current.Resources["IoC"]`. Register any new service/interface here.
- **Commands**: use `RelayCommand` (`UniversityWPF/Commands/RelayCommand.cs`) and the
  lazy-init pattern:
  ```csharp
  private ICommand _addStudentCommand;
  public ICommand AddStudentCommand =>
      _addStudentCommand ?? (_addStudentCommand = new RelayCommand(AddStudent));
  ```
- **Change notification**: implement `INotifyPropertyChanged`; raise changes through a
  helper using `[CallerMemberName]`. Backing fields are `_camelCase`, properties are
  `PascalCase`.
- **Naming**: interfaces `I*`, business classes `*Service`, view models `*ViewModel`,
  views `*View`. Namespaces follow the folder: `UniversityWPF.{Folder}`.
- **Validation**: Domain models carry `System.ComponentModel.DataAnnotations`
  attributes (`[Required]`, `[RegularExpression]`); the service layer validates via
  `IModelDataAnnotationCheck` (`ModelDataAnnotationCheck`).
- **Data access**: go through `IUnitOfWork` / `GenericRepository` — do not use the
  `DbContext` directly from ViewModels or Services' callers.

## Key files

| Path | Purpose |
|------|---------|
| `UniversityWPF/App.xaml.cs` | Unity container setup / DI registrations |
| `UniversityWPF/MainWindow.xaml(.cs)` | Tree navigation + ViewModel↔View `DataTemplate`s |
| `UniversityWPF/Commands/RelayCommand.cs` | `ICommand` implementation |
| `UniversityWPF/ViewModels/` | `InputsViewModel`, `ChartViewModel`, `GridViewModel`, `SchedulerViewModel`, `SpreadsheetViewModel`, `ReportViewModel` |
| `UniversityWPF/Views/` | Matching `*View.xaml` UserControls |
| `UniversityWPF/Models/` | UI-only presentation models (`BarModel`, `ChartModel`) |
| `Service/*Service.cs`, `Service/Interfaces/`, `Service/Common/` | Business logic + validation |
| `Domain/Models/` | Entities: `Student`, `Teacher`, `Discipline`, `Exam`, `Grade` |
| `Infrastructure/StudentDbContext.cs` | EF6 `DbContext` |
| `Infrastructure/UnitOfWork.cs`, `GenericRepository.cs` | Data-access patterns |
| `Infrastructure/Local/`, `UniversityLocalContext.cs` | Local XML persistence |
| `Infrastructure/Migrations/` | EF6 Code First migrations |

## Adding a feature (typical recipe)

1. Add/extend an entity in `Domain/Models/` (with DataAnnotations as needed).
2. Expose it through the data layer: a `GenericRepository` set and/or `UnitOfWork`
   member in `Infrastructure/`.
3. Add business logic to the relevant `*Service` (and its `I*Service` interface) in
   `Service/`; run validation via `IModelDataAnnotationCheck`.
4. Create/extend a `*ViewModel` in `UniversityWPF/ViewModels/`, injecting the service
   via the constructor and exposing `RelayCommand` properties.
5. Build the `*View.xaml` UserControl in `UniversityWPF/Views/` (bindings only).
6. Wire navigation in `MainWindow.xaml`: add a `RadTreeViewItem` and a `DataTemplate`
   mapping the new ViewModel to its View; handle it in `RadTreeView_ItemClick`.
7. Register any new service/interface in `UniversityWPF/App.xaml.cs`.
