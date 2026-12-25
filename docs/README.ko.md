# Film Me 문서

[English](README.md) · **한국어** · [Film Me](../README.ko.md)

처음이라면 [항구 이야기](workflow.ko.md#항구-이야기)부터 읽어 보세요. 친구가 질문을 던지고 화면 밖으로 걸어 나가는 가상의 장면을 따라 첫 요청부터 납품까지 살펴봅니다. [Film Flow와 Film Me의 연결](architecture.ko.md#film-flow와-film-me의-연결)에서는 누가 무엇을 결정하고 어떤 파일을 주고받는지 설명합니다.

**이 문서는 v1.4.1을 기준으로 합니다.** 채팅에서 요청하고 시안, 전체 시사본, 최종 납품본을 결정합니다. 제목에 ‘재개 전용’이 붙은 절은 계약 1.0~1.3으로 시작한 작품에만 해당합니다. 새 작품에는 적용하지 않습니다.

![처음 읽을 때와 도구를 찾을 때의 읽는 순서](figures/guide.ko.svg)

[도식 크게 보기](figures/guide.ko.svg) · [HTML 원본](figures/guide.ko.html)

## 바로 찾기

| 궁금한 것 | 바로 가기 |
| --- | --- |
| 역할마다 어떤 모델을 쓰나요? | [모델 조회표](models.ko.md#모델-조회표) |
| 원하는 기능에 무엇이 필요한가요? | [기능 조회표](architecture.ko.md#기능-조회표) |
| 무엇을 설치해야 하나요? | [설치 조회표](getting-started.ko.md#설치-조회표) |
| clone하면 어떤 스킬이 들어 있나요? | [포함 범위](skills.ko.md#clone-범위) · [27개 스킬 목록](skills.ko.md#27개-목록) |

저장소에는 프로젝트 가이드 27개와 각 스킬의 폴더 27개가 들어 있습니다. 감독은 장면에 도움이 되는 것만 골라 씁니다.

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

- [제작 흐름](workflow.ko.md)에서 항구 이야기를 읽고 요청부터 납품까지의 순서를 봅니다.
- [모델과 역할](models.ko.md)에서 담당 모델과 세션 구성을 봅니다.
- [결정과 납품](delivery.ko.md)에서 세 가지 결정과 수정 규칙을 확인합니다.

## Engineering

파일과 도구를 다룹니다.

- [작업공간](workspace.ko.md)에서 원본 보호와 폴더 구조를 봅니다.
- [로컬 스킬](skills.ko.md)에서 장면에 맞는 스킬과 clone에 포함된 범위를 찾습니다.
- [Workshop CLI](../workshop/README.ko.md)에서 명령 기준을 확인합니다.
- [렌더 VM](../workshop/renderer/README.ko.md)에서 감독이 작성한 코드를 별도 환경에서 영상으로 만드는 방법을 봅니다.

## 관심별 안내

| 지금 하고 싶은 일 | 읽는 순서 |
| --- | --- |
| 처음으로 작품 만들기 | [시작하기](getting-started.ko.md) → [제작 흐름](workflow.ko.md) → [결정과 납품](delivery.ko.md) |
| 감독의 편집 기준 이해하기 | [연출 방향](creative-direction.ko.md) → [편집 재료](materials.ko.md) → [레퍼런스 연구](references.ko.md) |
| 그래픽과 장면 합성 쓰기 | [연출 방향](creative-direction.ko.md#필요할-때만-그립니다) → [편집 재료](materials.ko.md) → [렌더 VM](../workshop/renderer/README.ko.md) |
| 모델 사용 범위 정하기 | [요청에 적을 수 있는 제한](getting-started.ko.md#첫-요청-보내기) → [모델과 역할](models.ko.md) |
| 중단된 작업 이어 가기 | [재개와 새로 만들기](workspace.ko.md#중단된-run-이어-가기) → [결정과 납품](delivery.ko.md) |
| 계약 1.2·1.3 Protected 작품 재개하기 | [실작 허용 기록](workspace.ko.md#실작-허용-기록) → [작업 지침](../AGENTS.md#모든-역할의-접근-경계) |
