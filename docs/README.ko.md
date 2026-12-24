# Film Me 문서

[English](README.md) · **한국어** · [Film Me](../README.ko.md)

처음이라면 [항구 이야기](workflow.ko.md#항구-이야기)부터 읽어 보세요. 친구가 질문을 던지고 화면 밖으로 걸어 나가는 가상의 장면을 따라 첫 요청부터 납품까지 살펴봅니다. [Film Flow와 Film Me의 연결](architecture.ko.md#film-flow와-film-me의-연결)에서는 누가 무엇을 결정하고 어떤 파일을 주고받는지 설명합니다.

![처음 읽을 때와 도구를 찾을 때의 읽는 순서](figures/guide.ko.svg)

[도식 크게 보기](figures/guide.ko.svg) · [HTML 원본](figures/guide.ko.html)

## 바로 찾기

| 궁금한 것 | 바로 가기 |
| --- | --- |
| 역할마다 어떤 모델을 쓰나요? | [모델 조회표](models.ko.md#모델-조회표) |
| 원하는 기능에 무엇이 필요한가요? | [기능 조회표](architecture.ko.md#기능-조회표) |
| 무엇을 설치해야 하나요? | [설치 조회표](getting-started.ko.md#설치-조회표) |
| clone하면 어떤 스킬이 들어 있나요? | [포함 범위](skills.ko.md#clone-범위) · [27개 스킬 목록](skills.ko.md#27개-목록) |

v1.2.0에는 활용 가이드 27개와 `SKILL.md` 13개가 있습니다. 개발 기기와 같은 파일은 7개, 외부 설치 전의 프로젝트판은 6개입니다. 나머지 14개는 가이드만 있습니다. 개발 기기의 외부 설치본 20개는 자동으로 설치되지 않으며, 감독은 [사용자가 고른 가이드](skills.ko.md#고른-사용법을-감독에게-전달하기)만 받습니다.

## Overview

전체 그림과 준비 과정을 다룹니다.

- [구조](architecture.ko.md)에서 Orca, Film Flow, Film Me와 사용자가 각각 무엇을 맡는지 살펴봅니다.
- [시작하기](getting-started.ko.md)에서 환경을 준비하고 첫 요청을 보냅니다.

## Creative

장면을 고르고 다듬는 기준을 다룹니다.

- [연출 방향](creative-direction.ko.md)에서 유머, 여백, 소리, 자막의 기준을 읽습니다.
- [레퍼런스 연구](references.ko.md)에서 연구 범위와 카드 사용법을 확인합니다.
- [편집 재료](materials.ko.md)에서 M01~M07을 적용하거나 생략하는 기준을 찾습니다.

## Production

작품 한 편이 만들어지는 과정을 다룹니다.

- [제작 흐름](workflow.ko.md)에서 항구 이야기를 읽고 9단계의 진행 조건을 확인합니다.
- [모델과 역할](models.ko.md)에서 담당 모델과 세션 구성을 봅니다.
- [승인과 납품](delivery.ko.md)에서 세 승인과 재시도 규칙을 확인합니다.

## Engineering

파일과 도구를 다룹니다.

- [작업공간](workspace.ko.md)에서 원본 보호와 폴더 구조를 봅니다.
- [로컬 스킬](skills.ko.md)에서 장면에 맞는 스킬과 clone에 포함된 범위를 찾습니다.
- [Workshop CLI](../workshop/README.ko.md)에서 명령 기준을 확인합니다.
- [렌더 VM](../workshop/renderer/README.ko.md)에서 감독이 작성한 코드를 별도 환경에서 영상으로 만드는 방법을 봅니다.

## 관심별 안내

| 지금 하고 싶은 일 | 읽는 순서 |
| --- | --- |
| 처음으로 작품 만들기 | [시작하기](getting-started.ko.md) → [제작 흐름](workflow.ko.md) → [승인과 납품](delivery.ko.md) |
| 감독의 편집 기준 이해하기 | [연출 방향](creative-direction.ko.md) → [편집 재료](materials.ko.md) → [레퍼런스 연구](references.ko.md) |
| 그래픽과 장면 합성 쓰기 | [연출 방향](creative-direction.ko.md#필요할-때만-그립니다) → [편집 재료](materials.ko.md) → [Workshop의 그래픽](../workshop/README.ko.md#그래픽) → [렌더 VM](../workshop/renderer/README.ko.md) |
| 실제 제작을 시작할 조건 확인하기 | [실작 허용 기록](workspace.ko.md#실작-허용-기록) → [작업 지침](../AGENTS.md#모든-역할의-접근-경계) |
| 모델 사용 범위 살피기 | [모델과 역할](models.ko.md) → [제작 흐름](workflow.ko.md) |
| 중단된 작업 이어 가기 | [작업공간](workspace.ko.md) → [승인과 납품](delivery.ko.md) |
